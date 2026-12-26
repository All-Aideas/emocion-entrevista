"""Pruebas de voz, reproducción y navegación sin captura de pantalla."""
import argparse
import functools
import http.server
import os
from pathlib import Path
import tempfile
import threading

from playwright.sync_api import sync_playwright
from construir import DESTINO, VERSION, construir

if DESTINO.read_text(encoding="utf-8") != construir():
    raise SystemExit("Antes de probar, ejecutá python web/construir.py")
QA = Path(os.environ.get("EMO_QA", "."))
VER = VERSION
capturas = Path(os.environ.get("EMO_CAPTURAS", tempfile.gettempdir()))


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


sv = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0), functools.partial(H, directory=str(DESTINO.parent))
)
threading.Thread(target=sv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{sv.server_port}/"
falso="window.YT={Player:function(d,o){const v=document.createElement('video');v.src='/prueba.webm';v.loop=true;v.style='width:100%;height:100%;display:block';d.replaceWith(v);let o0=o.playerVars.start,t0=performance.now(),s=2;window._y=this;window._v=v;const t=()=>s==1?o0+(performance.now()-t0)/1000:o0;this.getPlayerState=()=>s;this.getCurrentTime=t;this.seekTo=x=>{o0=x;t0=performance.now()};this.playVideo=()=>{t0=performance.now();s=1;v.play();o.events.onStateChange({data:1})};this.pauseVideo=()=>{o0=t();s=2;v.pause();o.events.onStateChange({data:2})};window._id=o.videoId;window._start=o.playerVars.start;setTimeout(()=>o.events.onReady(),20)}};onYouTubeIframeAPIReady()"
falso = falso.replace("v.src='/prueba.webm';", "").replace("v.play();", "")

def rutas(g):
    g.route("**/iframe_api", lambda r: r.fulfill(body=falso, content_type="text/javascript"))

with sync_playwright() as p:
    flags = []
    b = p.chromium.launch(channel="chrome", args=flags)
    er = []

    def abrir(W=1440, HH=900, ini=None, sin_video=False):
        g = b.new_page(viewport=dict(width=W, height=HH), reduced_motion="reduce")
        g.on("pageerror", lambda e: er.append(str(e)))
        if sin_video:
            g.route("**/iframe_api", lambda r: r.abort())
        else:
            rutas(g)
        if ini:
            g.add_init_script(ini)
        g.goto(URL, wait_until="domcontentloaded")
        g.wait_for_timeout(400)
        assert g.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"desborda {W}"
        return g

    g = abrir()
    assert g.locator("#yt").is_visible() and not g.locator("#esc").is_visible()
    assert g.evaluate("_id") == "lRtb_E_ve3k" and g.evaluate("_start") == 0
    assert g.locator("#donde").inner_text().startswith("0:00:00")
    assert g.locator(".tri section").count() == 3
    assert g.locator("#marked").is_hidden()
    assert g.locator("#faces").is_hidden()
    assert "9 segundos" in g.locator("#voiceNote").inner_text()
    g.locator("#buscar").evaluate("(e)=>{e.value=9;e.dispatchEvent(new Event('input'))}")
    assert g.locator("#oq").inner_text()=="Rosemblat"
    assert g.locator("#nivel rect").count()==10
    assert g.locator(".pair canvas").count() == 2
    assert not g.locator("#vivo,#switchMask,#activate").count()
    g.locator(".mr").first.locator("i").nth(51).click()
    assert "0:51:00" in g.locator("#donde").inner_text()
    assert "Minuto 51" in g.locator("#mq").inner_text() and "84" in g.locator("#mt").inner_text()
    g.close()
    for W, HH in ((360, 800), (390, 844), (1440, 900)):
        g = abrir(W, HH)
        assert g.locator("#g circle").count() == g.locator("#pk .fila").count() == 12
        assert g.locator("#tm .t").count() == g.locator("#sel option").count() == 16
        g.select_option("#sel", "7980")
        assert g.locator("#donde").inner_text() == "2:13:00 · Lali"
        assert g.locator("#buscar").input_value() == "7980"
        assert g.locator("#nq").inner_text().startswith("Se muestran 8 de 99")
        g.locator("#mas").click()
        assert g.locator("#pg .fila").count() == 16
        for nombre, n in (("Milei", 35), ("Rosemblat", 64)):
            g.locator(f"[data-p={nombre}]").click()
            assert f"8 de {n}" in g.locator("#nq").inner_text()
        g.locator("#suma summary").click()
        g.wait_for_selector("#ac path")
        assert g.locator("#ac path").count() == 2
        g.locator("#fuentes summary").click()
        assert g.locator(".ck a[href^=https]").count() == 14
        assert "No coincide" not in g.locator("#ck").inner_text()
        for nombre, n in (("Milei", 10), ("Rosemblat", 4)):
            g.locator(f"[data-c={nombre}]").click()
            assert g.locator(".ck").count() == n
        g.locator("#pk .fila").first.click()
        assert "0:25:51" in g.locator("#donde").inner_text()
        for i in range(4):
            g.locator("#rap button").nth(i).click()
        r = g.locator("#log").inner_text()
        assert "undefined" not in r and "NaN" not in r and "63,9" in r
        assert not g.locator("#fp").is_visible()
        assert g.evaluate("document.documentElement.scrollWidth<=innerWidth")
        g.close()

    g = abrir(sin_video=True)
    assert g.locator("#falta").is_visible() and g.locator("#vivo").is_hidden()
    g.screenshot(path=capturas / "entrevista-datos.png")
    g.locator("#capitulos").screenshot(path=capturas / "entrevista-capitulos.png")
    g.close()
    g = abrir(ini="window.claude={use:async()=>async(t,o)=>{window._p=t;return{text:'respuesta de prueba'}}}")
    assert "lRtb_E_ve3k" in g.locator("#yl").get_attribute("href")
    g.fill("#q", "¿Qué representa el índice?")
    g.click("#fp button")
    assert "respuesta de prueba" in g.locator("#log").inner_text()
    assert "promedio_por_capitulo" in g.evaluate("_p") and "Migraciones" not in g.evaluate("_p")
    b.close()
    sv.shutdown()
    sv.server_close()
    assert not er, er
    print("Pruebas de interfaz completas.")

