"""Pasos con modelos de IA (Colab con GPU)."""
import numpy as np, pandas as pd
from nucleo import paso

@paso
def transcribir(wav, dispositivo="cuda"):
    import whisper, soundfile as sf
    x, _ = sf.read(wav, dtype="float32"); m = whisper.load_model("turbo", device=dispositivo)
    r = m.transcribe(x, language="es", word_timestamps=True, condition_on_previous_text=False, verbose=False,
                     initial_prompt="Entrevista de Pedro Rosemblat a Javier Milei en Gelatina, Casa Rosada.")
    return [dict(ini=float(w["start"]), fin=float(w["end"]), txt=w["word"]) for s in r["segments"] for w in s["words"] if w["word"].strip()]

@paso
def huellas_voz(wav, trozos, dispositivo="cuda:0"):
    """Vector que describe el timbre de cada trozo (ECAPA, SpeechBrain)."""
    import torch, soundfile as sf
    from speechbrain.inference.speaker import EncoderClassifier
    enc = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", run_opts={"device": dispositivo})
    x, sr = sf.read(wav, dtype="float32"); E = []
    for r in trozos.itertuples():
        c = (r.ini + r.fin) / 2; h = max((r.fin - r.ini) / 2, .6); y = x[max(0, int((c - h) * sr)):int((c + h) * sr)]
        with torch.no_grad(): E.append(enc.encode_batch(torch.tensor(y)[None]).squeeze().cpu().numpy())
    return np.array(E)

@paso
def rasgos_voz(wav, trozos):
    import parselmouth, soundfile as sf
    x, sr = sf.read(wav, dtype="float64"); t = trozos.copy(); vol, ton = [], []
    for r in t.itertuples():
        y = x[int(r.ini * sr):int(r.fin * sr)]
        vol.append(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-6) if len(y) else np.nan)
        f = parselmouth.Sound(y, sr).to_pitch(pitch_floor=75, pitch_ceiling=400).selected_array["frequency"] if len(y) > sr * .2 else np.array([])
        f = f[f > 0]; ton.append(np.median(f) if len(f) else np.nan)
    t["volumen"], t["tono"] = vol, ton; t["ritmo"] = t.n / (t.fin - t.ini).clip(lower=.2); return t

@paso
def carga_texto(trozos, dispositivo=0):
    """Probabilidad de carga negativa de lo DICHO (habla del texto, no de la persona)."""
    from transformers import pipeline
    p = pipeline("text-classification", model="pysentimiento/robertuito-sentiment-analysis", top_k=None, device=dispositivo, truncation=True, max_length=128)
    t = trozos.copy()
    t["texto_neg"] = [next(x["score"] for x in r if x["label"] == "NEG") for r in p(t.txt.tolist(), batch_size=32)]; return t

@paso
def tono_emocional(wav, trozos, dispositivo="cuda"):
    """Modelo abierto de audeering (wav2vec2, MSP-Podcast): activacion y valencia de la VOZ, 0 a 1. No usa las palabras."""
    import torch, soundfile as sf
    from torch import nn
    from transformers import AutoConfig, Wav2Vec2Model
    from huggingface_hub import hf_hub_download
    from safetensors.torch import load_file
    ID = "audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim"; cfg = AutoConfig.from_pretrained(ID)
    try: sd = load_file(hf_hub_download(ID, "model.safetensors"))
    except Exception: sd = torch.load(hf_hub_download(ID, "pytorch_model.bin"), map_location="cpu", weights_only=True)
    base = Wav2Vec2Model(cfg); viejo = {"weight_g": "parametrizations.weight.original0", "weight_v": "parametrizations.weight.original1"}
    b = {k[9:]: v for k, v in sd.items() if k.startswith("wav2vec2.")}
    if not any("weight_g" in k for k in base.state_dict()):
        b = {next((k.replace(a, n) for a, n in viejo.items() if k.endswith(a)), k): v for k, v in b.items()}
    falta, sobra = base.load_state_dict(b, strict=False)
    if [k for k in falta if k != "masked_spec_embed"]: raise RuntimeError(f"pesos sin cargar: {falta[:4]}")
    d1, d2 = nn.Linear(cfg.hidden_size, cfg.hidden_size), nn.Linear(cfg.hidden_size, 3)
    d1.load_state_dict({k: sd[f"classifier.dense.{k}"] for k in ("weight", "bias")}); d2.load_state_dict({k: sd[f"classifier.out_proj.{k}"] for k in ("weight", "bias")})
    base, d1, d2 = [z.to(dispositivo).eval() for z in (base, d1, d2)]; x, sr = sf.read(wav, dtype="float32"); out = []
    with torch.no_grad():
        for r in trozos.itertuples():
            c = (r.ini + r.fin) / 2; h = max((r.fin - r.ini) / 2, .75); y = x[max(0, int((c - h) * sr)):int((c + h) * sr)]
            y = (y - y.mean()) / (y.std() + 1e-7)
            e = base(torch.tensor(y)[None].to(dispositivo)).last_hidden_state.mean(1); out.append(d2(torch.tanh(d1(e)))[0].cpu().numpy())
    o = np.array(out); t = trozos.copy(); t["voz_activacion"], t["voz_neg"] = o[:, 0], 1 - o[:, 2]   # orden del modelo: activacion, dominancia, valencia
    print(f"  activacion {o[:,0].min():.2f}-{o[:,0].max():.2f} | valencia {o[:,2].min():.2f}-{o[:,2].max():.2f}"); return t
