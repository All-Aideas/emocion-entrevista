"""Registro de operaciones, nunca de las entradas del periodista."""
import functools
import os
from pathlib import Path
import sys
from threading import Lock
import time

LOG = Path(__file__).resolve().parents[1] / "qa" / "recorrido.log"
_lock = Lock()
RAIZ = Path(__file__).resolve().parents[1]

# Nunca interpolar str(error). Puede incluir el glosario, el video o una ruta privada.
MOTIVOS = {
    "FileNotFoundError":"Falta un archivo requerido. Revisá la instalación.",
    "PermissionError":"El proceso no tiene permiso para acceder al recurso.",
    "ModuleNotFoundError":"Falta un módulo de Python. Ejecutá el chequeo del equipo.",
    "TimeoutError":"La operación superó el tiempo de espera.",
    "ConnectionAbortedError":"El cliente interrumpió la conexión.",
    "MemoryError":"No hay suficiente memoria disponible.",
    "UnidentifiedImageError":"El cuadro recibido no es un JPEG válido.",
    "ValueError":"El valor recibido está fuera del formato o intervalo permitido.",
    "KeyError":"Falta un campo necesario en los datos.",
    "TypeError":"El tipo recibido es incompatible con la operación.",
    "ZeroDivisionError":"El divisor vale cero.",
}
CAUSAS = {
    ("medir","ValueError"):"El bloque PCM debe ser mono, finito, de hasta un segundo y entre −1 y 1.",
    ("transcribir","ValueError"):"Verificá idioma, glosario, tiempo inicial y formato de audio.",
    ("procesar","ValueError"):"El tamaño del bloque o su marca de tiempo no son válidos.",
    ("detectar","ValueError"):"El cuadro debe medir entre 32 y 640 píxeles por lado.",
    ("cargar","RuntimeError"):"Falló la carga de los pesos del modelo local.",
}


def diagnosticar(error):
    """Devuelve solo nombres de código, rutas relativas y categorías conocidas."""
    vistos=set()
    origen=error
    while origen.__cause__ is not None and id(origen.__cause__) not in vistos:
        vistos.add(id(origen))
        origen=origen.__cause__
    tipo=type(origen).__name__
    funcion,donde="externa","fuera del proyecto"
    for exc in (origen,error):
        tb=exc.__traceback__
        while tb:
            codigo=tb.tb_frame.f_code
            fichero=Path(codigo.co_filename)
            if fichero.is_absolute() and fichero.is_relative_to(RAIZ):
                rel=fichero.relative_to(RAIZ)
                if rel.parts[0] in ("prensa","tests","scripts","iniciar.py") and rel.as_posix()!="prensa/flags.py":
                    funcion,donde=codigo.co_name,f"{rel.as_posix()}:{tb.tb_lineno}"
            tb=tb.tb_next
        if funcion!="externa":
            break
    motivo=CAUSAS.get((funcion,tipo),MOTIVOS.get(tipo,"Revisá la operación y el último paso completado."))
    if funcion=="procesar" and tipo=="RuntimeError":
        if origen.args==("Falta Whisper",):
            motivo="Falta Whisper. Ejecutá python iniciar.py --preparar."
        elif origen.args==("Falta XLM-T",):
            motivo="Falta XLM-T. Desactivá la opción neuronal o prepará el modelo."
    return dict(tipo=tipo,funcion=funcion,donde=donde,motivo=motivo)


def flag(error, nombre, estado="ROTO"):
    if os.environ.get("KIT_QA"):
        return
    linea = f"{time.time():.3f} [{estado}] {nombre}"
    if error is not None:
        d=diagnosticar(error)
        linea+=f" · {d['funcion']} @ {d['donde']} · {d['tipo']} · {d['motivo']}"
    print(linea, file=sys.stderr, flush=True)
    try:
        with _lock:
            LOG.parent.mkdir(exist_ok=True)
            if LOG.exists() and LOG.stat().st_size > 1024*1024:
                LOG.replace(LOG.with_suffix(".log.1"))
            with LOG.open("a", encoding="utf-8") as archivo:
                print(linea, file=archivo)
    except OSError as exc:
        print("[ROTO] recorrido", type(exc).__name__, file=sys.stderr)


def paso(fn):
    @functools.wraps(fn)
    def registrar(*args, **kwargs):
        flag(None, fn.__name__, "INICIO")
        try:
            resultado = fn(*args, **kwargs)
        except Exception as exc:
            flag(exc, fn.__name__)
            raise
        flag(None, fn.__name__, "OK")
        return resultado
    return registrar
