# @funcion  Medir voz y texto con modelos
# @criterio Con modelos de mentira: no pierde palabras, elige la carga negativa y mide volumen y tono. Los modelos reales sólo corren en Colab
# @riesgo   alto
# @archivos analisis/modelos.py
import sys, types
import numpy as np, pandas as pd, pytest, modelos
SR = 16000
def modulo(mp, nombre, **k):
    m = types.ModuleType(nombre); m.__dict__.update(k); mp.setitem(sys.modules, nombre, m); return m
TR = pd.DataFrame([dict(ini=0., fin=1., n=4, txt="que mal"), dict(ini=1., fin=2., n=2, txt="que bien")])
AUDIO = np.concatenate([np.full(SR, .1), np.full(SR, .01)])

def test_transcribir_saca_palabras_vacias(monkeypatch):
    pal = [dict(start=0, end=.5, word=" Hola"), dict(start=.5, end=.6, word=" "), dict(start=1, end=2, word=" che")]
    modulo(monkeypatch, "soundfile", read=lambda *a, **k: (AUDIO, SR)); modulo(monkeypatch, "whisper", load_model=lambda *a, **k: types.SimpleNamespace(transcribe=lambda x, **k: dict(segments=[dict(words=pal)])))
    assert modelos.transcribir("a.wav") == [dict(ini=0., fin=.5, txt=" Hola"), dict(ini=1., fin=2., txt=" che")]

def test_volumen_tono_y_ritmo(monkeypatch):
    class Sonido:
        def __init__(s, y, sr): s.y = y
        def to_pitch(s, **k): return types.SimpleNamespace(selected_array=dict(frequency=np.array([0, 100, 120, 140]) if s.y[0] > .05 else np.zeros(4)))
    modulo(monkeypatch, "soundfile", read=lambda *a, **k: (AUDIO, SR)); modulo(monkeypatch, "parselmouth", Sound=Sonido); t = modelos.rasgos_voz("a.wav", TR)
    assert t.volumen.round(1).tolist() == [-20, -40] and t.tono[0] == 120 and np.isnan(t.tono[1]) and t.ritmo.tolist() == [4, 2] and "volumen" not in TR

def test_carga_negativa_es_la_etiqueta_NEG(monkeypatch):
    modulo(monkeypatch, "transformers", pipeline=lambda *a, **k: lambda L, **k: [[dict(label="POS", score=.1), dict(label="NEG", score=.9 if "mal" in x else .2)] for x in L])
    assert modelos.carga_texto(TR).texto_neg.tolist() == [.9, .2]

def test_huellas_una_por_trozo(monkeypatch):
    class V(np.ndarray):
        cpu = lambda s: s; numpy = lambda s: np.asarray(s)
    class Nada:
        __enter__ = __exit__ = lambda s, *a: None
    enc = types.SimpleNamespace(encode_batch=lambda y: np.array([[[len(y[0]), y.max()]]]).view(V))
    modulo(monkeypatch, "torch", no_grad=Nada, tensor=np.array); modulo(monkeypatch, "soundfile", read=lambda *a, **k: (AUDIO, SR))
    for n in ("speechbrain", "speechbrain.inference"): modulo(monkeypatch, n)
    modulo(monkeypatch, "speechbrain.inference.speaker", EncoderClassifier=types.SimpleNamespace(from_hparams=lambda *a, **k: enc))
    E = modelos.huellas_voz("a.wav", TR); assert E.shape == (2, 2) and E[0, 1] == pytest.approx(.1)
