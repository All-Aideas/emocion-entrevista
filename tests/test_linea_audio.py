# @funcion  Armar la línea de audio
# @criterio Cada fragmento queda en su segundo exacto y se informa cuánto audio falta
# @riesgo   alto
# @archivos analisis/nucleo.py
import numpy as np, pytest, nucleo
from test_nucleo import test_tramo, test_linea

def test_fragmentos_desordenados():
    x, c = nucleo.armar_linea([(2, 3, np.ones(16000) * 2), (1, 2, np.ones(16000))]); assert x[16000] == 1 and x[32000] == 2 and c == 1

def test_direccion_sin_tiempos():
    with pytest.raises(ValueError): nucleo.tramo("https://x/audio/hola.mp3")
