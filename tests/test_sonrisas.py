# @funcion  Sonrisas por tema
# @criterio Cuenta sonrisas sólo en primeros planos y no informa temas con menos de 20 segundos
# @riesgo   medio
# @archivos analisis/datos_gestos.py
import json

def test_solo_primeros_planos(mini):
    import datos_gestos as d
    assert len(d.F) == 300 and d.F.son.max() == 60 and set(d.F.q) == {"M", "R"}

def test_porcentaje_por_tema(mini):
    import datos_gestos as d
    assert d.tema("M") == {"Jubilados": 0, "Patria": 100} and d.tema("M", 121) == {}

def test_genera_el_archivo(mini):
    import datos_gestos as d
    d.generar_sonrisas(); j = json.load(open("sonrisas.json", encoding="utf-8"))
    assert j["total"] == dict(M=50, R=100) and j["seg"] == dict(M=120, R=30) and j["palermo"] == 100 and j["momentos"][0]["cap"] == "Patria" and j["momentos"][0]["v"] == 60
