# @funcion Transcribir por idioma con glosario y reloj
# @criterio Respeta idioma, auto y glosario, conserva los tiempos y evita inventar texto en silencio
# @riesgo alto
# @archivos prensa/idioma.py
from types import SimpleNamespace as NS
import numpy as np
import pytest
from prensa.idioma import transcribir, polaridad

class Modelo:
    def transcribe(self, x, **params):
        self.params = params
        return [NS(text=" Good news ",start=.15,end=4),NS(text=" ",start=1,end=2)], NS(language="en")

@pytest.mark.parametrize("lang",["es","en","pt","fr","it","de","auto"])
def test_perfil(lang):
    m=Modelo()
    r=transcribir(m,np.full(16000,.4),lang,"Rosario, RJI",10)
    assert m.params["language"] == (None if lang=="auto" else lang)
    assert m.params["initial_prompt"]=="Rosario, RJI"
    assert r[0]["idioma"]==("en" if lang=="auto" else lang)
    assert (r[0]["inicio"],r[0]["fin"],r[0]["texto"])==(10.15,11.,"Good news")
    assert m.params["task"]=="transcribe" and m.params["vad_filter"]

def test_silencio_e_idioma_desconocido():
    assert transcribir(None,np.zeros(16000),"auto","",0)==[]
    with pytest.raises(ValueError):
        transcribir(None,np.ones(16000),"xx","",0)
    assert polaridad("good","ja",None) is None

def test_clasificador_y_reglas_separados():
    p=lambda t:[{"label":"Negative","score":.9}]
    assert polaridad("Good","en",p)["clase"]=="neg"
    assert polaridad("Not good","en",None)["clase"]=="neg"
    assert polaridad("no es malo","es",None)["clase"]=="pos"
    assert polaridad("La mesa","es",None) is None
