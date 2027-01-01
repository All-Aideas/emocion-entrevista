# @funcion  Volumen real
# @criterio Un carácter por décima de segundo: silencio abajo, fuerte arriba. Falta probarlo con el audio real
# @riesgo   medio
# @archivos analisis/datos_volumen.py
import json, numpy as np, datos_volumen as d

def test_niveles():
    x = np.concatenate([np.zeros(8000), np.full(8000, 10000.)]); v = d.niveles(x); assert len(v) == 20 and v == "A" * 10 + "_" * 10

def test_resto_que_no_llega_a_una_decima():
    x = np.random.default_rng(0).normal(0, 1000, 8000 + 799); assert len(d.niveles(x)) == 10

def test_archivo(tmp_path):
    (np.sin(np.arange(16000)) * np.linspace(1, 9000, 16000)).astype("<i2").tofile(tmp_path / "a.raw"); d.generar_volumen(tmp_path / "a.raw", tmp_path / "v.json"); v = [d.L.index(c) for c in json.load(open(tmp_path / "v.json"))]
    assert len(v) == 20 and v == sorted(v) and v[-1] == 63
