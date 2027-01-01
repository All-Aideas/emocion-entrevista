# @funcion Registro local sin datos
# @criterio Marca éxito y rotura sin escribir contenido, rutas del usuario ni mensajes de excepción
# @riesgo alto
# @archivos prensa/flags.py
import pytest
from prensa import flags

def test_recorrido(tmp_path,monkeypatch):
    monkeypatch.setattr(flags,"LOG",tmp_path/"log")
    monkeypatch.delenv("KIT_QA",raising=False)
    @flags.paso
    def procesar(valor):
        if valor:
            raise ValueError(valor)
        return 42
    assert procesar("")==42
    with pytest.raises(ValueError):
        procesar("privado")
    t=flags.LOG.read_text()
    assert "privado" not in t and "ROTO" in t and "OK" in t and "procesar" in t

def test_no_ocultar():
    with pytest.raises(ZeroDivisionError):
        flags.paso(lambda:1/0)()

def test_ubicacion_y_motivo_sin_datos(tmp_path,monkeypatch):
    import re
    from prensa.voz import medir
    monkeypatch.setattr(flags,"LOG",tmp_path/"recorrido.log")
    monkeypatch.delenv("KIT_QA",raising=False)
    with pytest.raises(ValueError):
        medir([5])
    linea=flags.LOG.read_text(encoding="utf8").splitlines()[-1]
    assert re.search(r"prensa/voz.py:\d+",linea)
    assert "medir" in linea and "PCM" in linea and str(tmp_path) not in linea

def test_causa_original_y_contexto():
    try:
        try:
            raise FileNotFoundError("C:/privado/identidad.mp3")
        except FileNotFoundError as e:
            raise RuntimeError("texto reservado") from e
    except RuntimeError as e:
        d=flags.diagnosticar(e)
    assert d["tipo"]=="FileNotFoundError" and "archivo" in d["motivo"].lower()
    assert "reservado" not in str(d) and "identidad" not in str(d)
    assert d["donde"].startswith("tests/test_prensa_flags.py:")

def test_fallback_sin_traceback():
    d=flags.diagnosticar(KeyError("datos secretos"))
    assert d["tipo"]=="KeyError" and "datos secretos" not in str(d)
