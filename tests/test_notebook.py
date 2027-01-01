# @funcion  Notebook de Colab
# @criterio El notebook publicado lleva el mismo código que analisis/, y sus celdas traen el audio, miden y exportan
# @riesgo   alto
# @archivos analisis/armar.py, analisis/celda_audio.py, analisis/celda_analisis.py, analisis/celda_salida.py
import json, os, types
import numpy as np, pandas as pd, pytest, armar, nucleo
from conftest import RAIZ, funcion_de

def test_el_notebook_esta_al_dia():
    nb = json.loads((RAIZ / "emocion_entrevista.ipynb").read_text(encoding="utf-8")); hay = [(c["cell_type"], "".join(c["source"])) for c in nb["cells"]]
    assert hay == armar.celdas(), "Rearmalo: cd analisis && python armar.py"

def test_bajar_reintenta_pero_respeta_un_no(monkeypatch):
    veces = []
    def pedir(fallos, codigo=None):
        def abrir(r, timeout):
            veces.append(1)
            if len(veces) <= fallos: e = OSError("x"); e.code = codigo; raise e
            return types.SimpleNamespace(read=lambda: b"ok")
        return types.SimpleNamespace(request=types.SimpleNamespace(urlopen=abrir, Request=lambda u, headers: u))
    reloj = types.SimpleNamespace(sleep=lambda s: None)
    assert funcion_de("celda_audio.py", "bajar", urllib=pedir(2), time=reloj)[0]("u") == b"ok" and len(veces) == 3
    veces.clear()
    with pytest.raises(OSError): funcion_de("celda_audio.py", "bajar", urllib=pedir(9, 403), time=reloj)[0]("u")
    assert len(veces) == 1   # sin permiso no insiste

def test_traer_audio():
    S = dict(sentences=[dict(audio="https://x/0-1000.mp3", text="Hola", speaker="Javier Milei", created_on="2026-12-23T10:00:00")]); pcm = np.ones(16000, "float32").tobytes()
    disco = types.SimpleNamespace(path=types.SimpleNamespace(exists=lambda f: True))   # como si ya estuviera bajado
    f, = funcion_de("celda_audio.py", "traer_audio", bajar=lambda u: json.dumps(S).encode(), API="api", os=disco, programa=lambda n: n, subprocess=types.SimpleNamespace(run=lambda *a, **k: types.SimpleNamespace(stdout=pcm)))
    fr, meta = f(); assert fr[0][:2] == (0, 1) and len(fr[0][2]) == 16000 and meta[0]["text"] == "Hola" and meta[0]["fin"] == 1

def medir(palabras, volumen=-20.):
    rasgos = lambda w, t: t.assign(volumen=volumen)
    f, = funcion_de("celda_analisis.py", "correr", sf=types.SimpleNamespace(write=lambda *a: None), W="a.wav", x=np.zeros(16000 * 200), rasgos_voz=rasgos, tono_emocional=lambda w, t: t,
                    carga_texto=lambda t: t.assign(texto_neg=.5), transcribir=lambda w: [dict(ini=i * .5, fin=i * .5 + .5, txt=" hola") for i in range(palabras)])
    return f(100, 180)

def test_correr_devuelve_los_tiempos_de_la_entrevista():
    t = medir(80); assert t.ini.min() == 100 and t.fin.max() == 140

def test_correr_frena_si_falta_texto_o_volumen():
    with pytest.raises(AssertionError, match="casi no hay texto"): medir(10)
    with pytest.raises(AssertionError, match="faltan rasgos"): medir(80, np.nan)

def salida(quienes):
    az = np.random.default_rng(0); tr = pd.DataFrame([dict(ini=i, fin=i + 9, quien=quienes[i // 10 % 2], txt="¿Qué pensás de este tema?", voz_dudosa=False, n=5, ritmo=2., volumen=az.normal(), tono=az.normal(), voz_activacion=az.normal(), voz_neg=az.normal(), texto_neg=az.uniform()) for i in range(0, 600, 10)])
    return funcion_de("celda_salida.py", "calcular_resultado", trozos=tr, T0=0, meta=[dict(ini=0, fin=600)], ref=[("Milei", "a", 0, 1)], acierto=dict(Milei=.9), cob=1., ref_yt=[0])[0]

def test_resultado_completo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path); serie, turnos, pic, preg = salida(["Milei", "Rosemblat"])(); j = json.load(open("resultado.json", encoding="utf-8"))
    assert {"serie", "turnos", "picos", "preguntas", "trozos", "referencia", "control", "reloj"} <= set(j) and len(j["serie"]) == len(serie) == 1200 and len(preg)

def test_resultado_frena_si_falta_una_persona(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(AssertionError, match="inválido"): salida(["Milei", "Milei"])()
    assert not os.path.exists("resultado.json")
