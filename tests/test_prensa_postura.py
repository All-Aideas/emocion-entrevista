# @funcion Postura y gesto sin identidad
# @criterio Extrae manos y hombros visibles, puntajes de gesto sin identidad y conserva la protección ante falta de modelos
# @riesgo medio
# @archivos prensa/postura.py
from types import SimpleNamespace as N
import numpy as np
from PIL import Image
from prensa.postura import extraer, plano

def test_mediciones_sin_identidad():
    p=[N(x=.25,y=.2,visibility=.8) for _ in range(33)]
    p[15].visibility=.1
    p[16].y=.8
    f=[N(x=.2,y=.3),N(x=.36,y=.5)]
    m=[N(category_name="jawOpen",score=.42),N(category_name="mouthSmileRight",score=.6),
       N(category_name="mouthSmileLeft",score=.8)]
    caras,cuerpos=extraer(N(face_landmarks=[f],face_blendshapes=[m]),N(pose_landmarks=[p]))
    assert len(caras)==len(cuerpos)==1
    assert caras[0]["gestos"]=={"apertura":.42,"sonrisa":.7}
    assert "15" not in cuerpos[0] and cuerpos[0]["16"]==[.25,.8] and "0" not in cuerpos[0]

def test_vacio_y_sin_modelo():
    assert extraer(N(face_landmarks=[],face_blendshapes=[]),N(pose_landmarks=[]))==([],[])
    assert plano(Image.new("RGB",(150,150)),None) is None

def test_error_de_modelo():
    def mal(x):
        raise RuntimeError()
    assert plano(Image.new("RGB",(150,150)),(mal,None,None)) is None
