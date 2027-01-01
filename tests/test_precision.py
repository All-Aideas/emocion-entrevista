# @funcion Medir la precisión de la transcripción
# @criterio Cuenta palabras cambiadas, omitidas y agregadas contra un texto escrito a mano, sin castigar mayúsculas ni puntuación
# @riesgo alto
# @archivos scripts/precision.py
import json
import pytest
from scripts.precision import comparar, medir_archivos

def test_cuenta_cada_tipo_de_error():
    r = comparar("we will not sell chips there", "We will sell chips right their.")
    assert (r["palabras"], r["omitidas"], r["agregadas"], r["cambiadas"]) == (6, 1, 1, 1)
    assert r["wer"] == 50.0 and ["there", "their"] in [list(c) for c in r["cambios"]]

def test_perfecto_y_todo_mal():
    assert comparar("It’s 5 chips.", "it's 5 CHIPS")["wer"] == 0
    assert comparar("one two", "")["wer"] == 100
    assert comparar("one", "a b c")["wer"] == 300
    with pytest.raises(ValueError):
        comparar(" ... ", "hola")

def test_una_negacion_perdida_se_avisa():
    assert comparar("we do not sell", "we do sell")["negaciones"] == 1
    assert comparar("we don't sell", "we do sell")["negaciones"] == 1
    assert comparar("we do not sell", "we do not sell it")["negaciones"] == 0

def test_lee_el_informe(tmp_path):
    (tmp_path/"prensa.json").write_text(json.dumps(dict(frases=[dict(inicio=4,texto="dear senators"), dict(inicio=0,texto="Good morning")],
        faltantes=[dict(tipo="texto",inicio=9,fin=12)])), encoding="utf8")
    (tmp_path/"ref.txt").write_text("Good morning, dear Senators.", encoding="utf8")
    r = medir_archivos(tmp_path/"prensa.json", tmp_path/"ref.txt")
    assert r["wer"] == 0 and r["faltantes"] == 1
