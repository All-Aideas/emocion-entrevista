"""Registro de operaciones, nunca de las entradas del periodista."""
import functools
import os
from pathlib import Path
import sys
from threading import Lock
import time

LOG = Path(__file__).resolve().parents[1] / "qa" / "recorrido.log"
_lock = Lock()


def flag(error, nombre, estado="ROTO"):
    if os.environ.get("KIT_QA"):
        return
    tipo = type(error).__name__ if error else ""
    linea = f"{time.time():.3f} [{estado}] {nombre} {tipo}"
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
