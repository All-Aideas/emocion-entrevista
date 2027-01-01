# @funcion Ritmo del habla
# @criterio Mide palabras por minuto en cada frase, compara solo dentro del mismo idioma y calla si la muestra es corta o no hay espacios
# @riesgo medio
# @archivos prensa/idioma.py, prensa/publico/informe.js
from types import SimpleNamespace as NS
import numpy as np
import pytest
from prensa.idioma import ritmo, transcribir

@pytest.mark.parametrize("lang,texto",[("es","uno dos tres cuatro cinco seis"),("en","we don't have any more water"),
    ("fr","l'eau est un droit pour tous"),("hi","हम सब पानी के लिए हैं")])
def test_seis_palabras_en_tres_segundos(lang,texto):
    assert ritmo(texto,lang,3)==120

def test_sin_muestra_suficiente():
    assert ritmo("hola a todos","es",3) is None
    assert ritmo("uno dos tres cuatro cinco seis","es",2.4) is None
    assert ritmo("水 质 问 题 很 严 重","zh",3) is None

def test_llega_en_cada_frase():
    m=NS(transcribe=lambda x,**k:([NS(text="uno dos tres cuatro cinco seis",start=0,end=3)],NS(language="es")))
    assert transcribir(m,np.full(48000,.4),"es","",0)[0]["ritmo"]==120
