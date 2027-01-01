# @funcion  Datos por segundo y por minuto
# @criterio Un dato por cada segundo de la entrevista, entre 0 y 99, y vacío donde nadie habla
# @riesgo   alto
# @archivos analisis/datos_hud.py
import json

def test_series(mini):
    import datos_hud
    datos_hud.generar_hud(); j = json.load(open("hud.json")); assert all(len(j[k]) == 8455 for k in ("q", "ten", "vol", "hz", "act", "neg")) and len(j["min"]) == 141
    assert set(j["q"]) == {"M", "R", "-"} and j["q"][5] == "M" and j["q"][45] == "R" and j["q"][19] == "-" and j["ten"][19] == 0
    assert all(0 <= x <= 99 for k in ("vol", "act", "neg") for x in j[k]) and max(j["vol"][7985:8090]) == 99
    v = sorted(x for x, q in zip(j["vol"], j["q"]) if q != "-"); assert 35 < v[len(v) // 2] < 65   # lo habitual queda al medio

def test_minutos(mini):
    import datos_hud
    datos_hud.generar_hud(); m = json.load(open("hud.json"))["min"]; ten, hz, ppm, seg = m[133]["M"]; assert ten > 80 and hz > 180 and ppm == 100 and seg <= 60 and m[0]["R"]
