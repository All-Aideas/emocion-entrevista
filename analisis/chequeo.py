"""Valida el anexo editorial. La única fuente de las fichas es chequeo.json."""
import json
from pathlib import Path
from urllib.parse import urlsplit

RUTA = Path(__file__).with_suffix(".json")


def leer_fichas(ruta=RUTA):
    fichas = json.loads(ruta.read_text(encoding="utf-8"))
    anterior = -1
    for i, ficha in enumerate(fichas, 1):
        if set(ficha) != {"q", "t", "a", "d", "f", "u"}:
            raise ValueError(f"Campos incorrectos en la ficha {i}")
        if ficha["q"] not in ("Milei", "Rosemblat"):
            raise ValueError(f"Interlocutor desconocido en la ficha {i}")
        if not isinstance(ficha["t"], int) or not anterior <= ficha["t"] < 8455 or ficha["t"] < 0:
            raise ValueError(f"Tiempo inválido o fuera de orden en la ficha {i}")
        anterior = ficha["t"]
        url = urlsplit(ficha["u"])
        if url.scheme != "https" or not url.hostname or not all(ficha[k].strip() for k in "adf"):
            raise ValueError(f"Revisar texto o fuente en la ficha {i}")
    return fichas


if __name__ == "__main__":
    print(f"{len(leer_fichas())} fichas de contexto con formato válido.")
