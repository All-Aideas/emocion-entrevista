# @funcion  Cortar en trozos
# @criterio Corta en pausas, en el fin de una oración y a los 6 segundos, sin perder palabras
# @riesgo   alto
# @archivos analisis/nucleo.py
import nucleo
from test_nucleo import P, test_trozos

def test_corta_a_los_seis_segundos():
    t = nucleo.armar_trozos([P(i * .5, i * .5 + .5, f" p{i}") for i in range(30)])
    assert ((t.fin - t.ini) <= 6).all() and t.n.sum() == 30 and len(t) > 1
