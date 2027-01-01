# @funcion  Poner nombre a las voces
# @criterio El que más pregunta es el entrevistador; con una sola voz avisa
# @riesgo   alto
# @archivos analisis/nucleo.py
import pandas as pd, pytest, nucleo
from test_nucleo import test_asigna_voces

def test_una_sola_voz_avisa():
    with pytest.raises(ValueError, match="una voz"): nucleo.asignar_voces(pd.DataFrame([dict(voz=0, voz_dudosa=False, n=5, txt="¿Hola?")] * 3))
