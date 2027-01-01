# @funcion  Reconocer cada voz por ejemplos
# @criterio Acierta más del 95% aunque uno hable mucho más y haya etiquetas malas
# @riesgo   alto
# @archivos analisis/nucleo.py
import numpy as np, pandas as pd, nucleo
from test_nucleo import test_voces_desbalanceadas

def test_voz_a_mitad_de_camino_queda_dudosa():
    a, b = np.eye(8)[0], np.eye(8)[1]; az = np.random.default_rng(0); E, tr, ref = [], [], []
    for i in range(40): q = i % 2; E.append((a, b)[q] + az.normal(size=8) * .01); tr.append(dict(ini=i * 5, fin=i * 5 + 4, n=5)); ref.append((("Milei", "Rosemblat")[q], "x", i * 5, i * 5 + 5))
    E.append(a + b); tr.append(dict(ini=900, fin=904, n=5)); t, ac = nucleo.voces_por_ejemplo(np.array(E), pd.DataFrame(tr), ref)
    assert min(ac.values()) == 1 and t.voz_dudosa.tolist() == [False] * 40 + [True]
