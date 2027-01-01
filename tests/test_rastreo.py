# @funcion  Rastreo de caras y cuerpos
# @criterio Con detectores de mentira: ubica las cabezas, distingue por lugar o ropa y no duplica. Falta probarlo con MediaPipe y el video
# @riesgo   alto
# @archivos analisis/rastreo.py
import base64, types
import numpy as np, rastreo as r
P = lambda **k: types.SimpleNamespace(**k)
def cuerpo(x, vis=1.):
    """33 puntos: cabeza a la altura .3 y hombros a .5, con centro en x."""
    q = [P(x=x + (i - 5) * .004, y=.3, visibility=vis) for i in range(11)] + [P(x=x - .08, y=.5, visibility=vis), P(x=x + .08, y=.5, visibility=vis)]; return q + [P(x=x, y=.7, visibility=0.)] * 20
def cara(son=.5):
    return P(face_landmarks=[[P(x=.25 + .5 * (i % 2), y=.25 + .5 * (i / 477)) for i in range(478)]], face_blendshapes=[[P(category_name="mouthSmileLeft", score=son), P(category_name="mouthSmileRight", score=son), P(category_name="jawOpen", score=.3)]])
det = lambda c: P(detect=lambda im: c); pose = lambda *c: P(detect=lambda im: P(pose_landmarks=list(c)))
NADIE = P(face_landmarks=[], face_blendshapes=[]); NEGRO = np.zeros((r.H, r.W, 3), "uint8")

def test_plano_general_de_izquierda_a_derecha():
    res, dos = r.analizar(det(cara()), pose(cuerpo(.8), cuerpo(.2)), NEGRO); assert dos and [x["q"] for x in res] == ["M", "R"] and res[0]["c"][0] < res[1]["c"][0]

def test_no_duplica_ni_cuenta_cuerpos_tapados():
    res, dos = r.analizar(det(NADIE), pose(cuerpo(.5), cuerpo(.51), cuerpo(.9, vis=.1)), NEGRO); assert len(res) == 1 and not dos and res[0]["cara"] is None

def test_ropa():
    a = NEGRO.copy(); assert r.ropa(a, 300, 100, 100) == "R"
    a[:] = (120, 160, 220); assert r.ropa(a, 300, 100, 100) == "M"
    a[:] = 0; a[100:110] = (120, 160, 220); assert r.ropa(a, 300, 100, 100) == "M"   # alcanza con un poco de camisa
    a[:] = 200; assert r.ropa(a, 300, 100, 100) == "" and r.ropa(a, 300, 359, 20) == ""

def test_zona():
    z = r.zona(det(cara(.4)), NEGRO, 320, 180, 100); assert z["p"].shape == (478, 2) and np.allclose(z["p"][0], [(270 + 25) / 640, (130 + 25) / 360]) and z["m"]["son"] == .4 and z["m"]["jaw"] == .3
    assert r.zona(det(cara()), NEGRO, -500, 180, 100) is None and r.zona(det(NADIE), NEGRO, 320, 180, 100) is None

def test_fila_y_empaque():
    con, _ = r.analizar(det(cara()), pose(cuerpo(.5)), NEGRO); sin, _ = r.analizar(det(NADIE), pose(cuerpo(.5)), NEGRO); a, b = r.fila(con), r.fila(sin)
    assert len(a["c"]) == 1 and not a["h"] and len(b["h"]) == 1 and not b["c"] and a["c"][0]["m"][r.CM.index("son")] == 50 and a["u"][0]["v"] == "1" * 13 + "0" * 20
    assert np.frombuffer(base64.b64decode(r.emp(np.array([[0, 1], [.5, 9]]))), "<i2").tolist() == [0, 4095, 2048, 4 * 4095]
