"""Construye el sitio sin una GPU, un navegador ni acceso a servicios externos."""
import argparse
import json
import re
from pathlib import Path

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
DESTINO = ROOT / "docs" / "index.html"
VERSION = "1.3.0"


def construir():
    html = (WEB / "plantilla.html").read_text(encoding="utf-8")
    rutas = {
        "DATOS": ROOT / "analisis" / "datos.json",
        "HUD": ROOT / "analisis" / "hud.json",
        "MALLA": WEB / "malla.json",
        "CHEQUEO": ROOT / "analisis" / "chequeo.json",
    }
    for clave, ruta in rutas.items():
        datos = ruta.read_text(encoding="utf-8").strip()
        json.loads(datos)
        html = html.replace(f"__{clave}__", datos.replace("<", "\\u003c"))
    html = html.replace("__VER__", VERSION)
    if re.search(r"__[A-Z]+__", html):
        raise ValueError("Hay marcadores sin completar en la plantilla")
    return html


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verifica sin escribir archivos")
    args = parser.parse_args()
    pagina = construir()
    if args.check:
        if DESTINO.read_text(encoding="utf-8") != pagina:
            raise SystemExit("El sitio está desactualizado. Ejecutá python web/construir.py")
        print("La página coincide con la plantilla y los datos.")
    else:
        DESTINO.parent.mkdir(exist_ok=True)
        DESTINO.write_text(pagina, encoding="utf-8", newline="\n")
        print(DESTINO)
