# @funcion Detectar rostros y advertir posible minoría
# @criterio Detecta en una foto de prueba, rechaza datos inválidos y protege ante duda, falla o modelo ausente
# @riesgo alto
# @archivos prensa/caras.py
import io
import numpy as np
import pytest
from PIL import Image
from skimage import data
from prensa.caras import detectar, riesgo

def jpeg(im):
    buf=io.BytesIO()
    im.save(buf,format="JPEG")
    return buf.getvalue()

def test_foto_real_y_fondo():
    f=detectar(jpeg(Image.fromarray(data.astronaut())),None)
    assert any(.25<r["x"]<.42 and r["estado"]=="sin estimar" for r in f)
    assert detectar(jpeg(Image.new("RGB",(320,180))),None)==[]
    assert set(f[0])=={"x","y","w","h","estado"}

def test_plano_con_gestos_y_aviso():
    from types import SimpleNamespace as N
    p=[N(x=.2,y=.2),N(x=.6,y=.7)]
    cara=N(detect=lambda x:N(face_landmarks=[p],face_blendshapes=[[]]))
    cuerpo=N(detect=lambda x:N(pose_landmarks=[]))
    r=detectar(jpeg(Image.new("RGB",(320,180))),None,(np.asarray,cara,cuerpo),completo=True)
    assert r["motor"]=="mediapipe" and r["caras"][0]["estado"]=="sin estimar"
    assert r["caras"][0]["gestos"]["sonrisa"]==0

@pytest.mark.parametrize("bad",[b"nada",b"",jpeg(Image.new("RGB",(1500,100)))])
def test_rechazo(bad):
    with pytest.raises((OSError,ValueError)):
        detectar(bad,None)

def test_preprocesamiento_y_cautela():
    class Red:
        def run(self,_,data):
            x=data["pixel_values"]
            assert x.shape==(1,3,224,224) and x.dtype==np.float32
            return [np.eye(9)[[self.i]]*10.]
    m=Red()
    im=Image.new("RGB",(55,55))
    for m.i in (0,1,2):
        assert riesgo(im,m)=="posible menor"
    m.i=6
    assert riesgo(im,m)=="protegido"
    assert riesgo(im,None)=="sin estimar"
    m.run=lambda *a:[np.zeros((1,9))]
    assert riesgo(im,m)=="incierto"
    m.run=lambda *a:(_ for _ in ()).throw(RuntimeError("falló"))
    assert riesgo(im,m)=="sin estimar"

def test_menor_repartido_entre_grupos_no_queda_incierto():
    """Ningún grupo llega a 0,5, pero casi toda la estimación cae entre 0 y 19 años."""
    p=np.array([.1,.42,.43,.01,.01,.01,.01,.005,.005])
    class Red:
        def run(self,*_):
            return [np.log(p)[None]]
    assert riesgo(Image.new("RGB",(55,55)),Red())=="posible menor"
