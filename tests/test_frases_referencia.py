# @funcion  Separar las frases de Chequeado
# @criterio Cada frase queda con quien la dijo, según las etiquetas de nombre
# @riesgo   medio
# @archivos analisis/nucleo.py
import nucleo
from test_nucleo import test_partes

def test_etiqueta_sin_texto_no_suma():
    assert nucleo.partes([dict(text="Javier Milei: ", speaker="Javier Milei", ini=0, fin=1)]) == []
