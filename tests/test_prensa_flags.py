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
