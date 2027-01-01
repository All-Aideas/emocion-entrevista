# @funcion  Exportar el resultado
# @criterio Guarda todas las tablas en un archivo con el aviso de que no detecta mentiras
# @riesgo   medio
# @archivos analisis/nucleo.py
import json, pandas as pd, nucleo
from test_nucleo import test_exportar

def test_lleva_el_aviso_y_los_acentos(tmp_path):
    f = nucleo.exportar(str(tmp_path / "r.json"), t=pd.DataFrame([dict(txt="qué", v=1.23456)])); j = json.load(open(f, encoding="utf-8"))
    assert j["t"] == [dict(txt="qué", v=1.235)] and "No detecta mentiras" in j["aviso"]
