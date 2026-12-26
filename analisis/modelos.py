"""Pasos con modelos de IA (Colab con GPU)."""
import os, urllib.request
import numpy as np, pandas as pd, cv2
from nucleo import paso, leer_cuadros

ZOO = "https://github.com/opencv/opencv_zoo/raw/main/models/"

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
def analizar_rostros(video, fps=2, inicio=0, dur=None, carpeta="modelos"):
    """Por cuadro: caja del rostro (0-1, sirve para la capa sobre el video), identidad y emocion aparente."""
    from sklearn.cluster import KMeans
    from hsemotion_onnx.facial_emotions import HSEmotionRecognizer
    os.makedirs(carpeta, exist_ok=True); f = {}
    for k, u in dict(det="face_detection_yunet/face_detection_yunet_2023mar.onnx", rec="face_recognition_sface/face_recognition_sface_2021dec.onnx").items():
        f[k] = os.path.join(carpeta, os.path.basename(u))
        if not os.path.exists(f[k]): urllib.request.urlretrieve(ZOO + u, f[k])
    det = cv2.FaceDetectorYN.create(f["det"], "", (1280, 720), .8); rec = cv2.FaceRecognizerSF.create(f["rec"], "")
    emo = HSEmotionRecognizer("enet_b0_8_best_afew"); filas, E, bocas = [], [], []
    for t, im in leer_cuadros(video, fps, inicio=inicio, dur=dur):
        _, caras = det.detect(im)
        for c in (caras if caras is not None else []):
            x, y, w, h = [int(v) for v in c[:4]]; x, y = max(x, 0), max(y, 0); rec_im = im[y:y + h, x:x + w]
            if w < 45 or h < 45 or rec_im.size == 0: continue
            _, s = emo.predict_emotions(cv2.cvtColor(rec_im, cv2.COLOR_BGR2RGB), logits=False)
            al = rec.alignCrop(im, c); bocas.append(cv2.cvtColor(al[76:110, 30:82], cv2.COLOR_BGR2GRAY)); e = rec.feature(al).ravel(); E.append(e / np.linalg.norm(e))
            q = {n.lower(): float(v) for n, v in zip(emo.idx_to_class.values(), s)}
            filas.append(dict(t=t, x=x / 1280, y=y / 720, w=w / 1280, h=h / 720, **q))
        if t % 60 == 0: print(f"\r  rostros hasta {t/60:.0f} min", end="", flush=True)
    print()
    if len(filas) < 10: raise RuntimeError("Casi no se detectaron rostros: revisar el video")
    d = pd.DataFrame(filas); E = np.array(E); km = KMeans(2, n_init=10, random_state=0).fit(E)
    d["cara"] = km.labels_; dist = np.sort(km.transform(E), axis=1)
    d["cara_dudosa"] = dist[:, 0] > .95   # terceros en cuadro o perfiles
    d["cara_neg"] = d[["anger", "contempt", "disgust"]].sum(axis=1)
    # movimiento de boca entre cuadros seguidos de la misma cara (para saber quien habla)
    d["mov"] = np.nan; ult = {}
    for i, (k, t) in enumerate(zip(d.cara, d.t)):
        if k in ult and 0 < t - d.t[ult[k]] <= 1.01 / fps: d.loc[i, "mov"] = cv2.absdiff(bocas[i], bocas[ult[k]]).mean()
        ult[k] = i
    print(f"  rostros por persona: {d.cara.value_counts().to_dict()} | dudosos: {d.cara_dudosa.mean():.0%}"); return d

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
