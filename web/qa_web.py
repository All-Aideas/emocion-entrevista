"""QA de la pagina: rearma docs/index.html y prueba pantalla, rastreo en vivo, archivo, version artifact y bot.
Necesita playwright y Chrome. Carpeta EMO_QA (por defecto /tmp/t): prueba.webm (video con una cara) y tv/ (paquete @mediapipe/tasks-vision)."""
import pathlib,http.server,threading,functools,os,re,sys
QA=pathlib.Path(os.environ.get('EMO_QA','/tmp/t')); A=pathlib.Path('../analisis')
from armar_web import armar,VER,paso
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def servidor(carpeta):
    """Sirve la pagina en un puerto libre, solo en esta computadora."""
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=carpeta));threading.Thread(target=s.serve_forever,daemon=True).start();return s
falso="window.YT={Player:function(d,o){const v=document.createElement('video');v.src='/prueba.webm';v.loop=true;v.style='width:100%;height:100%;display:block';d.replaceWith(v);let o0=o.playerVars.start,t0=performance.now(),s=2;window._y=this;window._v=v;const t=()=>s==1?o0+(performance.now()-t0)/1000:o0;this.getPlayerState=()=>s;this.getCurrentTime=t;this.seekTo=x=>{o0=x;t0=performance.now()};this.playVideo=()=>{t0=performance.now();s=1;v.play();o.events.onStateChange({data:1})};this.pauseVideo=()=>{o0=t();s=2;v.pause();o.events.onStateChange({data:2})};window._id=o.videoId;setTimeout(()=>o.events.onReady(),20)}};onYouTubeIframeAPIReady()"
def rutas(g):
    g.route('**/rastreo.json',lambda r:r.fulfill(status=404,body=''))
    g.route('**/iframe_api',lambda r:r.fulfill(body=falso,content_type='text/javascript')); g.route('**/prueba.webm',lambda r:r.fulfill(path=str(QA/'prueba.webm'),content_type='video/webm'))
    def cdn(r):
        p=QA/'tv'/re.split(VER+'/|/tv/',r.request.url)[1]; r.fulfill(path=str(p),content_type='application/wasm' if p.suffix=='.wasm' else 'text/javascript',headers={'access-control-allow-origin':'*'})
    g.route('**/npm/@mediapipe/**',cdn); g.route('**/tv/**',cdn)
@paso
def probar_pagina():
    from playwright.sync_api import sync_playwright
    pathlib.Path('../docs/index.html').write_bytes(armar().encode()); sv=servidor('../docs'); URL=f'http://127.0.0.1:{sv.server_port}/'
    SOLO=os.environ.get('EMO_SOLO')
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--auto-accept-this-tab-capture','--autoplay-policy=no-user-gesture-required','--use-angle=swiftshader','--enable-unsafe-swiftshader']); er=[]
        def abrir(W=1440,HH=900,url=URL,ini=None):
            g=b.new_page(viewport=dict(width=W,height=HH)); g.on('pageerror',lambda e:er.append(str(e))); g.on('console',lambda m:print('   ',m.text) if m.text.startswith('[') else None); rutas(g); ini and g.add_init_script(ini); g.goto(url,wait_until='domcontentloaded'); g.wait_for_timeout(900); assert g.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'desborda {W}'; return g
        # 1. pantalla inicial con el reproductor
        g=abrir(); assert g.locator('#yt').is_visible() and not g.locator('#esc').is_visible() and g.locator('#vivo').is_visible() and g.evaluate('_id')=='lRtb_E_ve3k'; g.screenshot(path='/tmp/q1_inicio.png')
        g.locator('.mr').first.locator('i').nth(51).click(); assert '0:51:00' in g.locator('#donde').inner_text() and 'Minuto 51' in g.locator('#mq').inner_text() and '80' in g.locator('#mt').inner_text(); print('1 inicio y minutos ok')
        # 2. rastreo en vivo capturando la pestaña, con los tres tipos de plano de la entrevista
        g.locator('#vivo').click(); g.wait_for_function("document.getElementById('estado').innerText.includes('en plano')",timeout=90000)
        def plano(t,cond,foto):
            g.evaluate(f'_v.currentTime={t}'); g.wait_for_function(cond,timeout=60000); g.wait_for_timeout(2500); g.screenshot(path=foto); return g.locator('#estado').inner_text()
        e=lambda k:f"document.getElementById('e{k}').innerText"
        print('   general:',plano(.3,f"{e('M')}.includes('mira')&&{e('R')}.includes('mira')&&document.getElementById('estado').innerText.startsWith('2 ')",'/tmp/q2a.png'))
        print('   camisa celeste:',plano(12.3,f"{e('M')}.includes('mira')&&{e('R')}.includes('Fuera')",'/tmp/q2b.png'))
        print('   remera negra:',plano(24.3,f"{e('R')}.includes('mira')&&{e('M')}.includes('Fuera')",'/tmp/q2c.png'))
        a=g.evaluate("(()=>{const e=document.getElementById('esc').getBoundingClientRect(),y=document.getElementById('yt').getBoundingClientRect(),v=document.getElementById('vivo').getBoundingClientRect();return[e.width/y.width,v.top-e.bottom]})()"); assert a[0]>1.4 and 0<=a[1]<30,a
        g.locator('#vivo').click(); assert not g.locator('#esc').is_visible() and g.locator('#yt').is_visible(); g.close(); print('2 rastreo ok; detener ok')
        # 3. archivo propio
        g=abrir(); g.set_input_files('#fi',str(QA/'prueba.webm')); g.wait_for_function("document.getElementById('estado').innerText.startsWith('2 ')",timeout=90000); g.wait_for_timeout(2500); assert not g.locator('#yt').is_visible(); g.screenshot(path='/tmp/q3_archivo.png'); g.close(); print('3 archivo ok')
        # 4. secciones, chequeo y respuestas
        for W,HH in ((390,844),(1440,900)):
            g=abrir(W,HH); assert g.locator('#g circle').count()==12 and g.locator('#pk .fila').count()==12 and g.locator('.ck').count()==14 and g.locator('.ck a[href^=http]').count()==14
            g.locator('[data-c=Rosemblat]').click(); assert g.locator('.ck').count()==4; g.locator('#pk .fila').nth(1).click(); assert '2:17:' in g.locator('#donde').inner_text(),g.locator('#donde').inner_text()
            assert g.locator('#lv .fila').count()==6 and g.locator('#av button').count()==2; g.locator('[data-l=positivo]').click(); assert 'felices' in g.locator('#lx').inner_text(); g.locator('#av button').first.click(); assert ('0:25:' in g.locator('#donde').inner_text() or '1:18:' in g.locator('#donde').inner_text()) and '0:' in g.locator('#donde').inner_text(); g.locator('#pal').click(); assert '1:08:1' in g.locator('#donde').inner_text()
            assert g.locator('#cod').get_attribute('href').endswith('All-Aideas/emocion-entrevista') and 'Ver en YouTube' not in g.locator('body').inner_text()
            for i in range(5): g.locator('#rap button').nth(i).click()
            r=g.locator('#log').inner_text(); assert 'undefined' not in r and 'NaN' not in r; assert not g.locator('#fp').is_visible(); g.screenshot(path=f'/tmp/q4_{W}.png',full_page=True); g.close()
        print('4 secciones ok')
        # 5. version artifact, con bot simulado
        g=abrir(ini="window.claude={use:async()=>async(t,o)=>{window._p=t;return{text:'respuesta de prueba'}}}"); assert g.locator('#falta').is_visible() and not g.locator('#yt').is_visible(); g.wait_for_timeout(700); g.screenshot(path='/tmp/q5_artifact.png')
        t0=g.locator('#donde').inner_text(); g.locator('#play').click(); g.wait_for_timeout(1500); assert g.locator('#donde').inner_text()!=t0; g.fill('#q','¿tema?'); g.click('#fp button'); g.wait_for_timeout(300); assert 'respuesta de prueba' in g.locator('#log').inner_text() and 'Migraciones' in g.evaluate('_p'); print('5 artifact y bot ok')
        # 6. artifact con un archivo de video: rastreo con los modelos propios, sin salir a internet
        g.set_input_files('#fi',str(QA/'prueba.webm')); g.wait_for_function("document.getElementById('estado').innerText.startsWith('2 ')",timeout=90000); g.wait_for_timeout(2500); assert g.locator('#esc').is_visible() and not g.locator('#falta').is_visible(); g.screenshot(path='/tmp/q6.png'); print('6 artifact con archivo ok')
        g.close()
        # 7. grabar el rastreo en vivo y reproducirlo solo en el artifact, sin cargar nada
        g=abrir(url=URL+'?grabar=6',ini="self.MOMENTOS=[{t:600,n:'general'},{t:1200,n:'otro'}]"); g.locator('#vivo').click(); g.wait_for_function('self.grabacion',timeout=90000); dato=g.evaluate('self.grabacion'); g.close(); import json; j=json.loads(dato); print('   grabado:',[(x['n'],len(x['fr']),len(x['fr'][-1]['c'])) for x in j['tramos']],len(dato)//1000,'KB'); assert len(j['tramos'])==2
        g=b.new_page(viewport=dict(width=1440,height=900)); g.on('pageerror',lambda e:er.append(str(e))); rutas(g); g.route('**/rastreo.json',lambda r:r.fulfill(body=dato,content_type='application/json')); g.add_init_script("window.claude={use:async()=>null}"); g.goto(URL,wait_until='domcontentloaded'); g.wait_for_function("document.getElementById('estado').innerText.includes('en plano')",timeout=20000); g.wait_for_timeout(1500); assert g.locator('#esc').is_visible() and not g.locator('#falta').is_visible() and g.locator('#ml button').count()==2; t0=g.locator('#donde').inner_text(); g.wait_for_timeout(1500); assert t0!=g.locator('#donde').inner_text(); g.screenshot(path='/tmp/q7.png'); print('7 rastreo grabado ok')
        g.close()
        # 8. celular: el rastreo grabado acompana al video de YouTube, sin permisos
        g=b.new_context(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True,device_scale_factor=2).new_page(); g.on('pageerror',lambda e:er.append(str(e))); rutas(g); g.route('**/rastreo.json',lambda r:r.fulfill(body=dato,content_type='application/json')); g.add_init_script("delete MediaDevices.prototype.getDisplayMedia"); g.goto(URL,wait_until='domcontentloaded'); g.wait_for_function("document.querySelectorAll('#ml button').length==2",timeout=20000); assert not g.locator('#vivo').is_visible() and not g.locator('#esc').is_visible(); g.screenshot(path='/tmp/q8a.png')
        g.locator('#ml button').first.click(); g.wait_for_function("!document.getElementById('esc').hidden&&document.getElementById('estado').innerText.includes('en plano')",timeout=20000); g.wait_for_timeout(1200); assert g.evaluate('document.documentElement.scrollWidth<=innerWidth') and g.locator('#yt').is_visible(); y=[g.evaluate(f"document.getElementById('{k}').getBoundingClientRect().{m}") for k,m in (('yt','bottom'),('esc','top'))]; assert y[1]>=y[0]-1,y; g.screenshot(path='/tmp/q8b.png'); g.evaluate('scrollTo(0,700)'); g.wait_for_timeout(500); assert abs(g.evaluate("document.getElementById('yt').getBoundingClientRect().top"))<2; print('8 celular ok')
        g.close()
        # 9. artifact con los fragmentos reales (carpeta EMO_CLIPS con rastreo.json y clips/; no se incluye en el repo)
        CL=os.environ.get('EMO_CLIPS')
        if CL:
            for W,HH,mov in ((1440,900,False),(390,844,True)):
                g=b.new_context(viewport=dict(width=W,height=HH),is_mobile=mov,has_touch=mov,device_scale_factor=2 if mov else 1).new_page(); g.on('pageerror',lambda e:er.append(str(e))); rutas(g); g.route('**/rastreo.json',lambda r:r.fulfill(path=CL+'/rastreo.json',content_type='application/json')); g.route('**/clips/*',lambda r:r.fulfill(path=CL+'/clips/'+r.request.url.split('/')[-1],content_type='video/mp4')); g.add_init_script("window.claude={use:async()=>null}"); g.goto(URL,wait_until='domcontentloaded')
                g.wait_for_function("document.getElementById('estado').innerText.includes('en plano')",timeout=30000); g.wait_for_timeout(3500); assert '0:00:' in g.locator('#donde').inner_text(); assert g.locator('#son').is_visible() and not g.locator('#arch').is_visible() and g.locator('#ml button').count()>=13; t=g.locator('#donde').inner_text(); g.wait_for_timeout(1500); assert t!=g.locator('#donde').inner_text(); assert g.evaluate('document.documentElement.scrollWidth<=innerWidth'); g.screenshot(path=f'/tmp/q9_{W}.png')
                g.locator('#ml button').nth(7).click(); g.wait_for_timeout(2500); assert '1:08:' in g.locator('#donde').inner_text(); assert g.locator('#son').get_attribute('aria-label')=='Silenciar',g.locator('#son').get_attribute('aria-label')
                seg=lambda:(lambda x:int(x[0])*60+int(x[1]))(g.locator('#tt').inner_text().split(' /')[0].split(':')); a=seg(); g.locator('#ade').click(); g.wait_for_timeout(700); b1=seg(); assert 4<=b1-a<=8,(a,b1); g.locator('#atr').click(); g.locator('#atr').click(); g.wait_for_timeout(700); assert seg()<b1-6
                c=g.locator('#lin').bounding_box(); g.mouse.click(c['x']+c['width']*.9,c['y']+11); g.wait_for_timeout(1500); assert '2:1' in g.locator('#donde').inner_text(),g.locator('#donde').inner_text(); tot=g.locator('#tt').inner_text(); print('   linea:',tot); g.mouse.click(c['x']+c['width']*.02,c['y']+11); g.wait_for_timeout(1500); assert '0:00:' in g.locator('#donde').inner_text(),g.locator('#donde').inner_text()
                g.locator('#son').click(); assert g.locator('#son').get_attribute('aria-label')=='Activar sonido'; g.locator('#son').click(); assert g.locator('#son').get_attribute('aria-label')=='Silenciar'; g.locator('#cp').click(); t=g.locator('#donde').inner_text(); g.wait_for_timeout(1200); assert t==g.locator('#donde').inner_text(); g.locator('.ck button').first.click(); assert 'YouTube' in g.locator('#aviso').inner_text() and '0:05:' in g.locator('#donde').inner_text(); g.locator('#ml button').nth(7).click(); g.wait_for_timeout(1500); g.screenshot(path=f'/tmp/q9b_{W}.png'); g.close()
            print('9 artifact con fragmentos reales ok')
        else: print('9 omitida: falta EMO_CLIPS')
        assert not er,er; print('QA web ok')
if __name__=='__main__': probar_pagina()
