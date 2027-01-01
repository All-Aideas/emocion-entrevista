# @funcion Voz directa por segundo
# @criterio Frecuencia y RMS conocidos, ruido sin tono, silencio sin falsos picos y entrada inválida
# @riesgo alto
# @archivos prensa/voz.py
import numpy as np
import pytest
from prensa.voz import medir

@pytest.mark.parametrize("f", [85, 120, 220, 370])
def test_frecuencia_real(f):
    x = np.sin(2*np.pi*f*np.arange(16000)/16000)
    a, b = medir(x*.1), medir(x*.4)
    assert abs(a["hz"]-f)<3 and abs(b["hz"]-f)<3
    assert a["db"] == pytest.approx(-23, abs=.1)
    assert b["db"] - a["db"] == pytest.approx(12,abs=.1)

def test_pausa_y_ruido():
    assert medir(np.zeros(16000))["hz"] is None
    assert medir(np.ones(16000)*.1)["hz"] is None
    assert medir(np.random.default_rng(6).normal(0,.1,16000))["hz"] is None
    assert medir(np.ones(500))["hz"] is None

@pytest.mark.parametrize("x",[[],[np.inf],np.zeros(16001),[[.2]],[2.]])
def test_rechaza(x):
    with pytest.raises(ValueError):
        medir(x)
