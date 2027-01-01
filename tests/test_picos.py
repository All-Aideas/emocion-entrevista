# @funcion  Encontrar picos
# @criterio Los picos salen sólo donde la persona habla, separados y de mayor a menor
# @riesgo   alto
# @archivos analisis/nucleo.py
import pandas as pd, nucleo
from test_nucleo import escena, test_pico_plantado, test_picos_solo_si_habla

def test_separados_y_ordenados():
    p = nucleo.picos(escena()[1], 3, 60)
    for _, d in p.groupby("quien"): assert d.tension.is_monotonic_decreasing and len(d) == 3 and min(abs(a - b) for a in d.t for b in d.t if a != b) >= 60
