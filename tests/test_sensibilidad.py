# @funcion  Sensibilidad de los pesos
# @criterio Con los pesos publicados nada cambia; con otros, dice cuántos picos y qué orden se mantienen
# @riesgo   medio
# @archivos analisis/sensibilidad.py
import pytest

@pytest.fixture
def s(mini):
    import informe, sensibilidad   # informe primero, con los datos inventados
    return sensibilidad

def test_mismos_pesos_mismo_resultado(s):
    r = s.comp(s.B)
    for q in "MR": assert r[q + "_picos"] == r[q + "_n"] and r[q + "_mismo_max"] and r[q + "_orden"] == 1
    assert r["M_top"] == "Lali" and r["M_lali"] == 1

def test_otra_senal_cambia_el_resultado(s):
    r = s.comp(dict(texto_neg=1)); assert r["M_picos"] < r["M_n"] and r["M_orden"] < 1

def test_muestra_la_tabla(s, capsys):
    s.mostrar_sensibilidad(2); out = capsys.readouterr().out; assert "pesos efectivos {'volumen': 20, 'tono': 13, 'voz_activacion': 33, 'voz_neg': 13, 'texto_neg': 20}" in out and "2 combinaciones" in out and "solo el modelo en ingles" in out
