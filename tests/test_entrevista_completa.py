# @funcion  Entrevista completa
# @criterio Con datos inventados: lee cuadros, corta en partes de alrededor de un minuto, une huecos cortos y comprime sin perder puntos. Falta probarlo con el video
# @riesgo   alto
# @archivos analisis/completo.py, analisis/armar_completo.py
import base64, gzip, pickle, types
import numpy as np, armar_completo as a, completo as c, rastreo
CARA = dict(p=np.random.default_rng(0).random((478, 2)), m={n: .5 for n in rastreo.CM})
def persona(q="M", cara=CARA): return dict(q=q, cara=cara, c=np.array([320., 180.]), l=100., p=np.random.default_rng(1).random((33, 2)), v=np.ones(33))

def test_puntos_en_su_recuadro():
    p = np.array([[.1, .2], [.3, .6], [.2, .4]]); b, k = a.p8(p); v = np.frombuffer(base64.b64decode(k), "uint8").reshape(-1, 2)
    assert b == [round(x * 4095) for x in (.1, .2, .3, .6)] and np.abs(v / 254 * [.2, .4] + [.1, .2] - p).max() < .005

def test_empaca_y_se_recupera():
    fr = [a.fila([persona()]) for _ in range(3)]; orig = [np.frombuffer(base64.b64decode(o["k"]), "uint8") for f in fr for g in "chu" for o in f[g]]
    d = np.frombuffer(gzip.decompress(base64.b64decode(a.empaca(fr))), "uint8"); n = len(orig[0]) + len(orig[1]); assert len(d) == 3 * n and (d[:n] == np.concatenate(orig[:2])).all() and not d[n:].any() and "k" not in fr[0]["c"][0]
    assert gzip.decompress(base64.b64decode(a.empaca([]))) == b""

def test_fila_sin_nadie_reconocible():
    assert a.fila([persona(q="", cara=None)]) == dict(c=[], h=[], u=[]); f = a.fila([persona(q="R", cara=None)]); assert not f["c"] and f["h"][0]["q"] == "R" and f["u"][0]["v"] == "1" * 33

def test_corta_en_el_silencio():
    ini = a.cortar(np.arange(0, 300, 1.), lambda t: abs(t % 60 - 0), fin=300); assert ini == [0, 60, 120, 180, 240]

def test_une_huecos_cortos_y_deja_los_largos():
    T = np.arange(20) / 6; vacio, lleno = [], [persona()]; R = lambda malos: [(t, vacio if k in malos else lleno) for k, t in enumerate(T)]
    assert a.sin_huecos(R({3, 4}), T) == [k for k in range(20) if k not in (3, 4)] and len(a.sin_huecos(R(set(range(3, 14))), T)) == 20 and len(a.sin_huecos(R({0, 19}), T)) == 20

def test_lee_un_video_de_prueba(tmp_path):
    import subprocess
    v = str(tmp_path / "v.mp4"); subprocess.run([c.programa("ffmpeg"), "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:d=2:r=30", v], check=True)
    f = list(c.cuadros(v, 0, 2)); assert len(f) == 12 and f[1][0] == 1 / 6 and f[0][1].shape == (360, 640, 3)

def test_rastrea_su_parte_y_sigue_donde_quedo(tmp_path, monkeypatch):
    llamadas = []; monkeypatch.setattr(c, "SAL", tmp_path); monkeypatch.setattr(c, "modelos", lambda: (0, 0)); monkeypatch.setattr(c, "analizar", lambda d, p, im: ([persona()], False))
    monkeypatch.setattr(c, "cuadros", lambda v, ini, dur: llamadas.append(ini) or iter([(ini, None)])); (tmp_path / "r0300.pkl").write_bytes(b"ya estaba")
    c.rastrear("v", 1, 2); assert llamadas == list(range(900, 8455, 600)) and (tmp_path / "r0300.pkl").read_bytes() == b"ya estaba" and pickle.load(open(tmp_path / "r0900.pkl", "rb"))[0][0] == 900

def test_medir_guarda_cortes_y_teclas(tmp_path, monkeypatch):
    monkeypatch.setattr(c, "SAL", tmp_path); monkeypatch.setattr(c, "programa", lambda n: n); monkeypatch.setattr(c.subprocess, "run", lambda o, **k: types.SimpleNamespace(stdout="0.0,\n2.5,\n", stderr="x pts_time:12.5 y\nz pts_time:30 w"))
    c.medir("v"); assert (tmp_path / "keys.txt").read_text().split() == ["0.0", "2.5"] and (tmp_path / "cortes.txt").read_text().split() == ["12.5", "30"]
