# @funcion  Momentos tranquilos y alivio
# @criterio Encuentra tramos calmos separados y los temas donde aflojan los dos
# @riesgo   medio
# @archivos analisis/datos_alivio.py
import json, pandas as pd

def test_ventanas_separadas(mini):
    import datos_alivio as d
    v = d.ventanas("Milei", "tension", True); t = [x["t"] for x in v]; assert len(v) == 3 and all(x["q"] == "Milei" and x["v"] < 60 for x in v) and min(abs(a - b) for a in t for b in t if a != b) > 200

def test_alivio_de_los_dos(mini):
    import datos_alivio as d
    s = pd.DataFrame([dict(quien=q, t=t, cobertura=1, tension=70 if t < 1224 else 50) for q in d.P2 for t in range(1000, 1500)])
    f = next(x for x in d.alivio(s) if x["t"] == 1224); assert f["M"] == f["R"] == [70, 50] and d.baja(f) == 20

def test_sin_datos_no_inventa(mini):
    import datos_alivio as d
    s = pd.DataFrame([dict(quien="Milei", t=t, cobertura=1, tension=70) for t in range(1000, 1500)]); f = next(x for x in d.alivio(s) if x["t"] == 1224); assert f["R"] is None and d.baja(f) == -99

def test_textos_cortos(mini):
    import datos_alivio as d
    assert d.corto("hola") == "hola" and d.corto("uno dos tres", 9) == "uno dos…"

def test_genera_el_archivo(mini):
    import datos_alivio as d
    d.generar_alivio(); j = json.load(open("alivio.json", encoding="utf-8")); assert set(j) == {"calma", "positivo", "alivio"} and len(j["calma"]) == 6 and all(d.baja(f) >= 5 for f in j["alivio"])
