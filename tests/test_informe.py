# @funcion  Informe por tema
# @criterio Cada segundo cae en su tema, usa la transcripción si está y si no los números, y muestra el resumen
# @riesgo   alto
# @archivos analisis/informe.py
import json, os

def test_temas(mini):
    import informe as i
    assert [i.cap(t) for t in (0, 57.9, 58, 8000, 8454)] == ["Apertura", "Apertura", "Jubilados", "Lali", "Cierre"] and [x for _, x in i.CAP] == sorted(x for _, x in i.CAP)

def test_momento_fuerte_cae_en_su_tema(mini):
    import informe as i
    m = i.hab[i.hab.quien == "Milei"].groupby("cap").tension.mean(); assert m.idxmax() == "Lali" and i.T.txt[0].split() == ["·"] * 30

def test_con_y_sin_transcripcion(mini, tmp_path, monkeypatch):
    import informe as i
    monkeypatch.chdir(tmp_path); os.environ.pop("SIN_TEXTO", None)
    for n, t in (("medidas", dict(n=2)), ("resultado", dict(n=2, txt="qué tal"))): (tmp_path / f"{n}.json").write_text(json.dumps(dict(trozos=[t]), ensure_ascii=False), encoding="utf-8")
    assert i.cargar()["trozos"][0]["txt"] == "qué tal"; os.environ["SIN_TEXTO"] = "1"; assert i.cargar()["trozos"][0]["txt"] == "· ·"

def test_muestra_el_resumen(mini, capsys):
    import informe as i
    i.mostrar_informe(); out = capsys.readouterr().out; assert "Milei 2:1" in out and "seg hablados" in out and "[OK]     mostrar_informe" in out
