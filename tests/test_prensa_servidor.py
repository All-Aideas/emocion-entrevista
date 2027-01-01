# @funcion Servidor local aislado
# @criterio Solo sirve recursos previstos por loopback, valida origen, formato y longitud y no expone archivos
# @riesgo alto
# @archivos prensa/servidor.py
import http.client
import threading
import json
import numpy as np
import pytest
from prensa.servidor import servidor

@pytest.fixture
def pedir():
    with servidor(0) as s:
        threading.Thread(target=s.serve_forever,daemon=True).start()
        def req(ruta,datos=None,**headers):
            c=http.client.HTTPConnection("127.0.0.1",s.server_port,timeout=10)
            h={"Origin":f"http://127.0.0.1:{s.server_port}","Content-Type":"application/octet-stream","X-Prensa":"1",**headers}
            c.request("POST" if datos is not None else "GET",ruta,body=datos,headers=h)
            r=c.getresponse()
            contenido=r.read()
            c.close()
            return r.status,contenido
        yield req
        s.shutdown()

def test_aislamiento(pedir):
    assert pedir("/")[0]==200 and pedir("/estado")[0]==200
    for url in ("/.git/config","/../README.md","/qa/recorrido.log","/iniciar.py"):
        assert pedir(url)[0]==404
    assert pedir("/",Host="example.org")[0]==403
    assert pedir("/voz",b"ok",Origin="https://example.org")[0]==403
    assert pedir("/voz",b"ok",**{"X-Prensa":"0"})[0]==403

def test_senal(pedir):
    x=np.zeros(16000,"<f4").tobytes()
    code,y=pedir("/voz",x)
    assert code==200 and json.loads(y)["hz"] is None
    assert pedir("/voz",b"xx")[0]==400
    assert pedir("/voz",x*2)[0]==413
    assert pedir("/voz",x,**{"Content-Type":"text/plain"})[0]==415
    assert pedir("/caras",b"bad")[0]==400
    assert pedir("/otra",b"x")[0]==404

def test_cliente_corta_conexion(monkeypatch):
    from types import SimpleNamespace
    from prensa import servidor as api
    registros=[]
    def cortar(*args):
        raise ConnectionAbortedError()
    monkeypatch.setattr(api,"flag",lambda e,n:registros.append((type(e),n)))
    api.Peticion.handle(SimpleNamespace(raw_requestline=b"",requestline="",close_connection=True,
                                       handle_one_request=cortar))
    assert registros==[(ConnectionAbortedError,"cliente desconectado")]

def test_fallo_localizable_y_sin_datos(pedir):
    code,b=pedir("/voz",np.array([2.],dtype="<f4").tobytes())
    assert code==400
    d=json.loads(b)["diagnostico"]
    assert d["funcion"]=="medir" and "PCM" in d["motivo"]
    assert d["donde"].startswith("prensa/voz.py:") and "Users" not in str(d)
