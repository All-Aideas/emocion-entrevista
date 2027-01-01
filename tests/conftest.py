"""Preparacion comun. Datos inventados y chicos: nada sale de la entrevista ni toca los archivos del proyecto."""
import ast, json, os, pathlib, sys, types
import numpy as np, pytest
RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "analisis"), str(RAIZ / "web"), str(RAIZ)]
import nucleo

@pytest.fixture(autouse=True)
def entorno(monkeypatch):
    """Cada prueba arranca en analisis/ y deja los pesos y las variables como estaban."""
    monkeypatch.chdir(RAIZ / "analisis"); pesos, env = dict(nucleo.PESOS), dict(os.environ); yield
    nucleo.PESOS.clear(); nucleo.PESOS.update(pesos); os.environ.clear(); os.environ.update(env)

def trozos_inventados():
    """Una entrevista de mentira: hablan por turnos y Milei sube la voz en el tema Lali (desde 7980)."""
    az = np.random.default_rng(1); out = []
    for k, i in enumerate(range(0, 8440, 20)):
        q = "Rosemblat" if k % 3 == 2 else "Milei"; alto = q == "Milei" and 7980 <= i < 8100
        out.append(dict(ini=i, fin=i + 18, n=30, quien=q, voz_dudosa=False, volumen=az.normal(-20, 1) + 9 * alto, tono=az.normal(140, 5) + 60 * alto, ritmo=2.0,
                        voz_activacion=az.normal(.5, .03) + .4 * alto, voz_neg=az.normal(.5, .03), texto_neg=az.uniform(.2, .3)))
    return out

@pytest.fixture(scope="session")
def carpeta_mini(tmp_path_factory):
    d = tmp_path_factory.mktemp("mini"); g = lambda n, x: (d / n).write_text(json.dumps(x), encoding="utf-8")
    g("medidas.json", dict(trozos=trozos_inventados(), reloj=[dict(audio=0, hora=0), dict(audio=100, hora=130)])); g("alineacion.json", [[0, 0]])
    # gestos: Milei sonrie en 4100-4159 y no en Jubilados; una fila lejana y otra con los dos en cuadro no cuentan
    fila = lambda t, q, son, dos=0, ancho=12: [t, q, dos, ancho, 0, 0, 0, son, 0, 0, 0, 0]
    g("gestos.json", [fila(4100 + k / 2, "M", 60) for k in range(120)] + [fila(100 + k / 2, "M", 5) for k in range(120)] + [fila(200 + k / 2, "R", 50) for k in range(60)]
      + [fila(300, "M", 99, ancho=3), fila(301, "M", 99, dos=1), [302, "", 0, 0]])
    return d

@pytest.fixture
def mini(carpeta_mini, monkeypatch):
    """Carpeta con los datos inventados: los guiones leen y escriben ahi."""
    monkeypatch.chdir(carpeta_mini); return carpeta_mini

def funcion_de(archivo, *nombres, **entorno_):
    """Saca funciones de una celda del notebook sin ejecutar el resto (el resto necesita Colab)."""
    arbol = ast.parse((RAIZ / "analisis" / archivo).read_text(encoding="utf-8")); defs = [x for x in arbol.body if isinstance(x, ast.FunctionDef) and x.name in nombres]
    assert len(defs) == len(nombres), f"falta una funcion en {archivo}"
    e = {**{k: getattr(nucleo, k) for k in dir(nucleo) if not k.startswith("_")}, **entorno_}; exec(compile(ast.Module(defs, []), archivo, "exec"), e); return [e[n] for n in nombres]

def _falta(n):
    try: __import__(n); return False
    except ImportError: return True
# rastreo.py importa MediaPipe y OpenCV al empezar. Si no estan, se ponen dobles: las pruebas nunca usan los modelos reales.
if _falta("mediapipe"):
    mp = types.ModuleType("mediapipe"); mp.Image = lambda image_format, data: data; mp.ImageFormat = types.SimpleNamespace(SRGB=1)
    tareas, py = types.ModuleType("mediapipe.tasks"), types.ModuleType("mediapipe.tasks.python"); py.vision = types.SimpleNamespace(); py.BaseOptions = object
    sys.modules.update({"mediapipe": mp, "mediapipe.tasks": tareas, "mediapipe.tasks.python": py})
if _falta("cv2"):
    cv = types.ModuleType("cv2"); cv.INTER_CUBIC = 2
    cv.resize = lambda z, t, interpolation=None: z[np.arange(t[1]) * z.shape[0] // t[1]][:, np.arange(t[0]) * z.shape[1] // t[0]]; sys.modules["cv2"] = cv
