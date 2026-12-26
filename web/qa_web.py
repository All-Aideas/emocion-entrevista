"""Pruebas del sitio con reproductor y asistente simulados.

Con --rastreo se necesita EMO_QA con prueba.webm de tres planos y tv/
(paquete local de MediaPipe). La prueba optativa captura su propia pestaña.
"""
import argparse
import functools
import http.server
import os
from pathlib import Path
import tempfile
import threading

from playwright.sync_api import sync_playwright
from construir import DESTINO, VERSION, construir

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--rastreo", action="store_true")
args = parser.parse_args()
if args.rastreo and "EMO_QA" not in os.environ:
    parser.error("Definí EMO_QA para las pruebas con video.")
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
if not args.rastreo:
    falso = falso.replace("v.src='/prueba.webm';", "").replace("v.play();", "")


def rutas(g):
    g.route("**/iframe_api", lambda r: r.fulfill(body=falso, content_type="text/javascript"))
    if not args.rastreo:
        return
    g.route("**/prueba.webm", lambda r: r.fulfill(path=QA / "prueba.webm", content_type="video/webm"))

    def cdn(r):
        p=QA/'tv'/r.request.url.split(VER+'/')[1]; r.fulfill(path=str(p),content_type='application/wasm' if p.suffix=='.wasm' else 'text/javascript',headers={'access-control-allow-origin':'*'})
    g.route('**/npm/@mediapipe/**',cdn)


with sync_playwright() as p:
    flags = ["--auto-accept-this-tab-capture", "--autoplay-policy=no-user-gesture-required",
             "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if args.rastreo else []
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
    assert g.locator("#vM").inner_text() == g.locator("#vR").inner_text() == "–"
    g.locator(".mr").first.locator("i").nth(51).click()
    assert "0:51:00" in g.locator("#donde").inner_text()
    assert "Minuto 51" in g.locator("#mq").inner_text() and "84" in g.locator("#mt").inner_text()
    if args.rastreo:
        # 2. rastreo en vivo capturando la pestaña, con los tres tipos de plano de la entrevista
        g.locator('#vivo').click(); g.wait_for_function("document.getElementById('estado').innerText.includes('en plano')",timeout=90000)
        def plano(t,cond,foto):
            g.evaluate(f'_v.currentTime={t}'); g.wait_for_function(cond,timeout=60000); g.wait_for_timeout(2500); g.screenshot(path=foto); return g.locator('#estado').inner_text()
        e=lambda k:f"document.getElementById('e{k}').innerText"
        print('   general:',plano(.3,f"{e('M')}.includes('mirada')&&{e('R')}.includes('mirada')&&document.getElementById('estado').innerText.startsWith('2 ')",capturas/'q2a.png'))
        print('   camisa celeste:',plano(12.3,f"{e('M')}.includes('mirada')&&{e('R')}.includes('Fuera')",capturas/'q2b.png'))
        print('   remera negra:',plano(24.3,f"{e('R')}.includes('mirada')&&{e('M')}.includes('Fuera')",capturas/'q2c.png'))
        a=g.evaluate("(()=>{const e=document.getElementById('esc').getBoundingClientRect(),y=document.getElementById('yt').getBoundingClientRect(),v=document.getElementById('vivo').getBoundingClientRect();return[e.width/y.width,v.top-e.bottom]})()"); assert a[0]>1.4 and 0<=a[1]<30,a
        g.locator('#vivo').click(); assert not g.locator('#esc').is_visible() and g.locator('#yt').is_visible(); g.close(); print('2 rastreo ok; detener ok')
        # 3. archivo propio
        g=abrir(); g.set_input_files('#fi',str(QA/'prueba.webm')); g.wait_for_function("document.getElementById('estado').innerText.startsWith('2 ')",timeout=90000); g.wait_for_timeout(2500); assert not g.locator('#yt').is_visible(); g.screenshot(path=capturas/'q3_archivo.png'); g.close(); print('3 archivo ok')
    else:
        g.close()
        print("Rastreo con video omitido. Se activa con --rastreo.")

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
    assert g.locator("#falta").is_visible() and "lRtb_E_ve3k" in g.locator("#yl2").get_attribute("href")
    g.locator("#play").click()
    g.wait_for_timeout(1500)
    assert not g.locator("#donde").inner_text().startswith("0:00:00")
    g.fill("#q", "¿Qué representa el índice?")
    g.click("#fp button")
    assert "respuesta de prueba" in g.locator("#log").inner_text()
    assert "promedio_por_capitulo" in g.evaluate("_p") and "Migraciones" not in g.evaluate("_p")
    b.close()
    sv.shutdown()
    sv.server_close()
    assert not er, er
    print("Pruebas de interfaz completas.")
