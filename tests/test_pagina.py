# @funcion  Página web
# @criterio La página publicada es exactamente la que sale de la plantilla y los datos, sin huecos sin llenar
# @riesgo   alto
# @archivos web/armar_web.py, web/plantilla.html, docs/index.html
import re, pytest, armar_web as w
from conftest import RAIZ

def test_publicada_al_dia():
    s = w.armar(); assert s.encode() == (RAIZ / "docs" / "index.html").read_bytes() and not re.search(r"__[A-Z]+__", s) and w.VER in s

def test_hueco_sin_llenar_avisa(tmp_path, monkeypatch):
    (tmp_path / "plantilla.html").write_text("<p>__OTRO__</p>"); (tmp_path / "malla.json").write_text("[]"); monkeypatch.setattr(w, "AQUI", tmp_path)
    with pytest.raises(ValueError, match="__OTRO__"): w.armar()

def test_un_dato_no_puede_cerrar_el_script(tmp_path, monkeypatch):
    (tmp_path / "plantilla.html").write_text("__MALLA__"); (tmp_path / "malla.json").write_text('"</script>"'); monkeypatch.setattr(w, "AQUI", tmp_path); assert w.armar() == '"\\u003c/script>"'
