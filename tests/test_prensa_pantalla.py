# @funcion Pantalla y controles de prensa
# @criterio Controles legibles sin superposición, tres anchos, error sin archivo, pausa, fuentes y exportación reales en Chrome
# @riesgo alto
# @archivos prensa/publico/index.html, prensa/publico/prensa.css, prensa/publico/estudio.js, scripts/probar_prensa.py
import threading

import pytest
from playwright.sync_api import sync_playwright

from prensa.servidor import servidor
from scripts import probar_prensa


# Comparar rectángulos de controles independientes. El input transparente de archivo
# se comprueba por la etiqueta que opera como botón. Colores sólidos de esta pantalla.
REVISION = """() => {
  const problemas = []
  const rgb = s => s.match(/[0-9.]+/g).map(Number)
  const lum = s => rgb(s).slice(0,3).reduce((a,v,i)=>{
    const x=v/255
    return a+[.2126,.7152,.0722][i]*(x<=.04045 ? x/12.92 : ((x+.055)/1.055)**2.4)
  },0)
  const scope=document.querySelector('dialog[open]') || document
  const controles=[...scope.querySelectorAll('button,select,summary,#elegir,#url,#glosario,#buscar,input[type=checkbox]')]
    .filter(el=>el.getClientRects().length && el.checkVisibility())
  if(document.documentElement.scrollWidth>innerWidth) problemas.push('ancho total')
  if(!controles.length) problemas.push('sin controles')
  for (const [i,el] of controles.entries()) {
    const r=el.getBoundingClientRect(), n=el.id||el.dataset.tipo||el.tagName
    if(r.left<0 || r.right>innerWidth || r.width<1 || r.height<1 ||
       el.matches('button,summary,#elegir') && el.scrollWidth>el.clientWidth+1) problemas.push('recorte '+n)
    for(const otro of controles.slice(i+1)) {
      const o=otro.getBoundingClientRect()
      if(Math.min(r.right,o.right)-Math.max(r.left,o.left)>1 &&
         Math.min(r.bottom,o.bottom)-Math.max(r.top,o.top)>1) problemas.push('solape '+n+' '+(otro.id||otro.dataset.tipo))
    }
    if(el.matches('input[type=checkbox],:disabled')) continue
    const estilo=getComputedStyle(el)
    if(parseFloat(estilo.fontSize)<12) problemas.push('letra '+n)
    let bg=el
    while(bg && rgb(getComputedStyle(bg).backgroundColor)[3]===0) bg=bg.parentElement
    if(!bg) { problemas.push('fondo '+n); continue }
    const a=lum(estilo.color), b=lum(getComputedStyle(bg).backgroundColor)
    if((Math.max(a,b)+.05)/(Math.min(a,b)+.05)<4.5) problemas.push('contraste '+n)
  }
  return problemas
}"""


@pytest.fixture
def navegador():
    with servidor(0) as srv, sync_playwright() as pw:
        hilo = threading.Thread(target=srv.serve_forever, daemon=True)
        hilo.start()
        browser = pw.chromium.launch(channel="chrome", headless=True)
        try:
            yield browser, f"http://127.0.0.1:{srv.server_port}/"
        finally:
            browser.close()
            srv.shutdown()
            hilo.join(timeout=5)


@pytest.mark.parametrize("ancho", [1440, 768, 390])
def test_controles(navegador, ancho):
    browser, url = navegador
    p = browser.new_page(viewport={"width": ancho, "height": 844}, locale="es-AR")
    p.set_default_timeout(7000)
    errores = []
    p.on("pageerror", lambda exc: errores.append(type(exc).__name__))
    p.goto(url)
    p.wait_for_selector("#iniciar:enabled")
    assert p.evaluate(REVISION) == []
    p.click("#equipo")
    assert p.is_visible("#detalle") and p.inner_text("#revision").strip()
    assert p.evaluate(REVISION) == []
    p.click(".cerrar")
    assert not p.is_visible("#detalle")
    p.click("#iniciar")
    assert p.is_visible("#aviso") and p.is_enabled("#iniciar")
    p.click("summary")
    p.fill("#glosario", "estación, puerto")
    p.check("#grabar")
    assert p.is_checked("#grabar")
    p.select_option("#idioma", "pt")
    assert p.input_value("#idioma") == "pt"
    # Verificar la URL sin salir a Internet ni usar cuentas.
    p.evaluate("()=>{window.open=(...args)=>{window.destino=args}}")
    for tipo in ("pantalla", "camara", "youtube", "archivo"):
        boton = p.locator('[data-tipo="'+tipo+'"]')
        boton.click()
        assert boton.get_attribute("aria-pressed") == "true"
        assert p.evaluate(REVISION) == []
        if tipo == "youtube":
            p.fill("#url", "https://example.org/")
            p.click("#abrir")
            assert p.is_visible("#aviso") and not p.evaluate("!!window.destino")
            p.fill("#url", "https://youtu.be/abcdefghijk")
            p.click("#abrir")
            assert "abcdefghijk" in p.evaluate("window.destino[0]")
            assert "noopener" in p.evaluate("window.destino[2]")
    p.set_input_files("#file", {"name": "archivo"*23+".wav", "mimeType": "audio/wav", "buffer": b"QA"})
    assert p.evaluate(REVISION) == []
    assert not errores
    # Control negativo de la propia inspección.
    p.locator("#iniciar").evaluate("""el=>{
        el.style.setProperty('width','1800px','important')
        el.style.setProperty('color','white','important')
        el.style.setProperty('background','white','important')
    }""")
    problemas = p.evaluate(REVISION)
    assert "recorte iniciar" in problemas and "contraste iniciar" in problemas
    p.close()


@pytest.mark.parametrize("ancho", [1440, 768, 390])
def test_tres_idiomas(navegador, ancho):
    browser, url = navegador
    contexto = browser.new_context(viewport={"width": ancho, "height": 844}, locale="en-US")
    p = contexto.new_page()
    p.set_default_timeout(7000)
    p.goto(url)
    p.wait_for_selector("#iniciar:enabled")
    assert p.inner_text("#iniciar") == "Start analysis" and p.evaluate("document.documentElement.lang") == "en"
    p.click("summary")
    restos = """()=>[...document.querySelectorAll('[data-t]')].filter(el=>
        el.textContent!==Textos.t(el.dataset.t) && !/\\{/.test(Textos.idiomas.es[el.dataset.t])).map(el=>el.dataset.t)"""
    for lang, boton, aviso in (("pt", "Iniciar análise", "Escolha um arquivo"), ("es", "Empezar análisis", "Elegí un archivo"),
                               ("en", "Start analysis", "Choose a video")):
        p.select_option("#pantalla", lang)
        p.click("#iniciar")
        assert p.inner_text("#iniciar") == boton and p.inner_text("#aviso").startswith(aviso)
        assert p.evaluate(restos) == []
        assert p.evaluate(REVISION) == []
        p.click("#equipo")
        assert "Python" in p.inner_text("#revision") and p.evaluate(REVISION) == []
        p.click(".cerrar")
    # La elección se recuerda.
    p.select_option("#pantalla", "pt")
    p.reload()
    p.wait_for_selector("#iniciar:enabled")
    assert p.inner_text("#iniciar") == "Iniciar análise"
    contexto.close()


def test_fuentes_y_descargas(tmp_path, monkeypatch):
    monkeypatch.setattr(probar_prensa, "ROOT", tmp_path)
    probar_prensa.prueba(None)


def test_aviso_persistente_sin_modelo(navegador):
    browser, url = navegador
    p = browser.new_page(locale="es-AR")
    def parcial(route):
        estado=route.fetch().json()
        estado.update(edad=None, listo=False, puede_iniciar=True)
        route.fulfill(json=estado)
    p.route("**/estado", parcial)
    p.goto(url)
    p.wait_for_selector("#iniciar:enabled", timeout=9000)
    assert "Sin estimación" in p.inner_text("#estado")
    p.click('[data-tipo="youtube"]')
    assert p.is_visible("#sinEdad") and "Sin detección" in p.inner_text("#sinEdad")
    p.select_option("#pantalla","en")
    assert "Limited mode" in p.inner_text("#sinEdad")
    p.close()


@pytest.mark.parametrize("simular", [False, True])
def test_mascara_desde_primer_cuadro(navegador,tmp_path,simular):
    """Fuente local conocida. La variante simulada controla la rama del aviso."""
    import av
    import json
    import numpy as np
    from skimage import data

    fuente=tmp_path/"muestra.mp4"
    imagen=data.astronaut()
    with av.open(str(fuente),"w") as out:
        pista=out.add_stream("libx264",rate=10)
        pista.width=pista.height=512
        pista.pix_fmt="yuv420p"
        for _ in range(36):
            out.mux(pista.encode(av.VideoFrame.from_ndarray(imagen,format="rgb24")))
        out.mux(pista.encode())
    browser, url=navegador
    p=browser.new_page(locale="es-AR")
    p.set_default_timeout(15000)
    if simular:
        p.route("**/caras",lambda r:r.fulfill(json={"motor":"control","cuerpos":[],"caras":[
            {"x":.35,"y":.15,"w":.17,"h":.17,"estado":"posible menor"}]}))
    p.goto(url)
    p.wait_for_selector("#iniciar:enabled")
    disponible=p.is_hidden("#sinEdad")
    p.set_input_files("#file",str(fuente))
    p.click("summary")
    if p.is_checked("#asr"):
        p.uncheck("#asr")
    p.check("#grabar")
    p.click("#iniciar")
    p.wait_for_selector("#json:enabled")
    for ext in ("webm","json"):
        with p.expect_download() as descarga:
            p.click("#"+ext)
        descarga.value.save_as(tmp_path/("control."+ext))
    d=json.loads((tmp_path/"control.json").read_text(encoding="utf8"))
    estados=[c["estado"] for plano in d["planos"] for c in plano["caras"]]
    assert estados and not any(x["tipo"]=="detector" for x in d["faltantes"])
    if simular:
        assert "posible menor" in estados and "posible menor" in p.inner_text("#caras")
    elif disponible:
        assert d["modelos"]["edad"]["sha256"] and "sin estimar" not in estados
    else:
        assert set(estados)=={"sin estimar"} and d["modelos"]["edad"] is None
    # Zona central del rostro en el lienzo 768 x 432. Debe perder detalle incluso
    # antes de que vuelva la respuesta del detector. La máscara es azul oscuro.
    detalle=lambda x:float(np.mean(np.abs(np.diff(x.astype(float),axis=1))))
    original=detalle(imagen[96:145,196:245])
    assert original>4
    with av.open(str(tmp_path/"control.webm")) as video:
        assert not video.streams.audio
        regiones=[frame.to_ndarray(format="rgb24")[81:122,334:374] for frame in video.decode(video=0)]
    assert len(regiones)>3
    assert max(map(detalle,regiones)) < original/2
    assert any(np.max(np.abs(z.mean(axis=(0,1))-[17,40,70]))<8 for z in regiones)
    p.close()
