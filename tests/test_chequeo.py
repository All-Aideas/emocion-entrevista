# @funcion  Chequeo de datos
# @criterio Cada dato chequeado tiene persona, momento, veredicto conocido y fuente, y el archivo publicado está al día
# @riesgo   alto
# @archivos analisis/chequeo.py
import json, chequeo
from conftest import RAIZ

def test_datos_completos():
    assert len(chequeo.D) == 14
    for q, t, e, a, d, f, u in chequeo.D: assert q in ("Milei", "Rosemblat") and 0 < t < 8455 and e in ("Coincide", "Coincide en parte", "No coincide", "En discusión") and a and d and f and u.startswith("http")

def test_archivo_al_dia_y_en_orden(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path); chequeo.guardar_chequeo(); lee = lambda p: json.loads(p.read_text(encoding="utf-8")); j = lee(tmp_path / "chequeo.json")
    assert j == lee(RAIZ / "analisis" / "chequeo.json") and [x["t"] for x in j] == sorted(x["t"] for x in j)
