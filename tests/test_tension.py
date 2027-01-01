# @funcion  Índice de tensión
# @criterio 50 es lo habitual de cada persona, un momento fuerte sube y el ruido no parece tensión
# @riesgo   alto
# @archivos analisis/nucleo.py
import numpy as np, nucleo
from test_nucleo import escena, test_z_constante, test_pico_plantado, test_acumulado_crece, test_ruido_no_parece_tension, test_pesos

def test_habitual_es_50_y_queda_entre_0_y_100():
    s = escena()[1]; s = s[s.cobertura > 0]
    for _, d in s.groupby("quien"): assert abs(d.tension.median() - 50) < 3 and d.tension.between(0, 100).all()

def test_z_acota_valores_extremos():
    assert nucleo.z_propio([0, 1, 2, 3, 1000]).max() == 4

def test_pesos_publicados():
    assert {k: round(v * 15) for k, v in nucleo.PESOS.items()} == {"volumen": 3, "tono": 2, "voz_activacion": 5, "voz_neg": 2, "texto_neg": 3}
