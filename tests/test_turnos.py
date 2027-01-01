# @funcion  Unir turnos
# @criterio Une lo seguido de la misma persona y corta si pasan más de 2 segundos o cambia quien habla
# @riesgo   medio
# @archivos analisis/nucleo.py
import pandas as pd, nucleo
from test_nucleo import test_turnos

def test_silencio_largo_corta():
    t = nucleo.unir_turnos(pd.DataFrame([dict(ini=0, fin=1, quien="A", txt="a"), dict(ini=3.1, fin=4, quien="A", txt="b")])); assert list(t.txt) == ["a", "b"]
