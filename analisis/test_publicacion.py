"""Coherencia del material que se puede verificar sin descargar el audio."""
from collections import Counter
import json
from pathlib import Path
from xml.etree import ElementTree

import armar
from chequeo import leer_fichas

RAIZ = Path(__file__).resolve().parents[1]


def leer(nombre):
    return json.loads((RAIZ / "analisis" / nombre).read_text(encoding="utf-8"))


def test_notebook_sin_salidas_y_actualizado():
    notebook = json.loads(armar.RUTA.read_text(encoding="utf-8"))
    assert notebook == armar.generar()
    assert not any(celda.get("outputs") for celda in notebook["cells"])


def test_capitulos_y_picos_publicados():
    d = leer("datos.json")
    assert list(d["medias"]) == [nombre for nombre, _ in d["cap"]]
    assert len(d["cap"]) == 16
    assert [t for _, t in d["cap"]] == sorted({t for _, t in d["cap"]})
    for nombre in ("Milei", "Rosemblat"):
        serie = d["serie"][nombre]
        assert len(serie) == 1691
        assert all(v is None or 0 <= v <= 100 for v in serie)
        picos = sorted(x["t"] for x in d["picos"] if x["q"] == nombre)
        assert len(picos) == 6
        assert all(b - a >= 60 for a, b in zip(picos, picos[1:]))
    assert len(d["preg"]) == 99
    for fila in d["picos"] + d["preg"]:
        assert 0 <= fila["t"] < 8455 and 0 <= fila["v"] <= 100
        assert fila["cap"] == [nom for nom, t in d["cap"] if t <= fila["t"]][-1]


def test_minutos_y_cobertura():
    hud = leer("hud.json")
    assert Counter(hud["q"]) == {"M": 6606, "R": 1008, "-": 841}
    assert len(hud["min"]) == 141
    for k in ["ten", "vol", "hz", "act", "neg"]:
        assert len(hud[k]) == len(hud["q"])
    for i, minuto in enumerate(hud["min"]):
        for q in "MR":
            indices = range(i * 60, min((i + 1) * 60, len(hud["q"])))
            valores = [hud["ten"][j] for j in indices if hud["q"][j] == q]
            if len(valores) < 3:
                assert minuto[q] is None
            else:
                assert minuto[q][3] == len(valores)
                assert minuto[q][0] == round(sum(valores) / len(valores))


def test_anexo_separado():
    fichas = leer_fichas()
    assert Counter(f["q"] for f in fichas) == {"Milei": 10, "Rosemblat": 4}
    assert all("e" not in f for f in fichas)


def test_vista_estatica():
    from web import vista
    svg = vista.RUTA.read_text(encoding="utf-8")
    assert svg == vista.generar()
    ElementTree.fromstring(svg)
