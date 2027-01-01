# @funcion Palabras, grupos y posibles muletillas
# @criterio Cuenta pares contiguos, repeticiones y muletillas por idioma sin cruzar frases ni mezclar idiomas
# @riesgo medio
# @archivos prensa/idioma.py
import pytest
from prensa.idioma import analizar

@pytest.mark.parametrize("lang,frase,par,relleno",[
    ("es","O sea, agua potable. Agua potable","agua potable","o sea"),
    ("en","You know, clean water. Clean water","clean water","you know"),
    ("pt","Tipo água limpa, água limpa","água limpa","tipo"),
    ("de","Ähm gutes Wasser. Gutes Wasser","gutes wasser","ähm"),
    ("it","Ehm acqua pulita, acqua pulita","acqua pulita","ehm"),
    ("fr","Euh eau potable, eau potable","eau potable","euh")])
def test_por_idioma(lang,frase,par,relleno):
    info=analizar(frase,lang)
    assert info["pares"][par]==2 and info["muletillas"][relleno]==1
    assert len(info["pares"])==1

def test_bordes():
    assert analizar("bien bien","es")["repetidas"]=={"bien":1}
    assert analizar("agua y salud","es")["pares"]=={}
    assert analizar("","es")["palabras"]=={}
    assert analizar("eh","ja")["muletillas"]=={}
    assert analizar("este año","es")["muletillas"]=={}
