# @funcion  Datos de la página
# @criterio Arma picos, preguntas, series y promedios por tema, y deja los pesos como estaban
# @riesgo   alto
# @archivos analisis/datos_pagina.py
import json

def test_archivo_de_la_pagina(mini):
    import datos_pagina as d
    antes = dict(d.nucleo.PESOS); d.generar_pagina(); j = json.load(open("datos.json", encoding="utf-8"))
    assert len(j["cap"]) == len(j["medias"]) == 16 and {q: len(s) for q, s in j["serie"].items()} == dict(Milei=1691, Rosemblat=1691) and d.nucleo.PESOS == antes
    p = max((x for x in j["picos"] if x["q"] == "Milei"), key=lambda x: x["v"]); assert p["cap"] == "Lali" and p["v"] > 80 and max((v["Milei"], c) for c, v in j["medias"].items() if v["Milei"])[1] == "Lali"

def test_pesos_alternativos(mini):
    import datos_pagina as d
    assert set(d.rk) == {"elegidos", "solo voz", "iguales"} | {"sin " + k for k in d.base} and all(r["Milei"].idxmax() == "Lali" for r in d.rk.values())
