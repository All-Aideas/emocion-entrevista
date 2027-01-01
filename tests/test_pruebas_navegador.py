# @funcion  Preparación de las pruebas en Chrome
# @criterio El servidor de prueba entrega la página sólo en esta compu y reemplaza YouTube y MediaPipe. La pasada en Chrome se corre a mano
# @riesgo   medio
# @archivos web/qa_web.py, web/qa_completo.py
import types, urllib.error, urllib.request
import pytest, qa_completo, qa_web

@pytest.mark.parametrize("m", [qa_web, qa_completo])
def test_servidor(m, tmp_path):
    (tmp_path / "index.html").write_text("hola"); s = m.servidor(str(tmp_path)); url = f"http://127.0.0.1:{s.server_port}/"
    try:
        assert s.server_address[0] == "127.0.0.1" and urllib.request.urlopen(url, timeout=5).read() == b"hola"
        with pytest.raises(urllib.error.HTTPError): urllib.request.urlopen(url + "no.html", timeout=5)
    finally: s.shutdown(); s.server_close()

def test_rutas_reemplazadas():
    R = {}; qa_web.rutas(types.SimpleNamespace(route=lambda p, f: R.__setitem__(p, f))); r = lambda url="": types.SimpleNamespace(request=types.SimpleNamespace(url=url), fulfill=lambda **k: visto.update(k)); visto = {}
    R["**/iframe_api"](r()); assert "window.YT" in visto["body"]; R["**/rastreo.json"](r()); assert visto["status"] == 404
    R["**/npm/@mediapipe/**"](r("https://cdn/npm/@mediapipe/tasks-vision@" + qa_web.VER + "/wasm/a.wasm")); assert visto["content_type"] == "application/wasm" and visto["path"].replace("\\", "/").endswith("tv/wasm/a.wasm")
