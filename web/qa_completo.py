'''Prueba del reproductor con la entrevista completa. Necesita docs/completo/ (analisis/completo.py), playwright y Chrome.'''
import http.server,threading,functools,pathlib,sys
TV=pathlib.Path(__import__('os').environ.get('EMO_QA','/tmp/t'))/'tv'  # paquete @mediapipe/tasks-vision
DOCS=str(pathlib.Path(__file__).resolve().parent.parent/'docs')
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'analisis'));from nucleo import paso
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def servidor(carpeta):
    """Sirve la pagina en un puerto libre, solo en esta computadora."""
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=carpeta));threading.Thread(target=s.serve_forever,daemon=True).start();return s
@paso
def probar_completo():
    from playwright.sync_api import sync_playwright
    sv=servidor(DOCS)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=document-user-activation-required'])
        for W,HH,art in((1440,900,True),(390,844,True),(1440,900,False)):
            g=b.new_page(viewport=dict(width=W,height=HH));er=[];g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:'ROTO' in m.text and er.append(m.text));g.route('**/vision_bundle.mjs',lambda r:r.fulfill(path=str(TV/'vision_bundle.mjs'),content_type='text/javascript'));g.route('**/index.html',lambda r:r.fulfill(body=open(DOCS+'/index.html').read().replace('let tP=0,tick=0;','let tP=0,tick=0;self.Z={mover,desde,ahora,saltar,get rp(){return rp},get rv(){return rv}};'),content_type='text/html'));art and g.add_init_script("window.claude={use:async()=>null}");g.goto(f'http://127.0.0.1:{sv.server_port}/index.html')
            S=lambda:(g.locator('#oir').is_visible(),g.locator('#cp').get_attribute('aria-label'),g.locator('#tt').inner_text(),g.locator('#donde').inner_text(),g.locator('#estado').inner_text())
            g.wait_for_timeout(6000);print(W,'al abrir',S());g.screenshot(path=f'/tmp/f{W}.png');assert '/ 2:20:54' in g.locator('#tt').inner_text()
            g.mouse.click(200,120);g.wait_for_timeout(500);assert not g.locator('#oir').is_visible()
            g.locator('#ade').click();g.wait_for_timeout(500);print('+5',S())
            c=g.locator('#lin').bounding_box();g.mouse.click(c['x']+c['width']*.5,c['y']+11);g.wait_for_timeout(3000);print('50%',S());assert '1:1' in S()[2][:4]
            g.mouse.move(c['x']+c['width']*.5,c['y']+11);g.mouse.down();[(g.mouse.move(c['x']+c['width']*(.5-k*.03),c['y']+11),g.wait_for_timeout(60)) for k in range(12)];g.mouse.up();g.wait_for_timeout(2500);print('arrastrar',S())
            g.locator('#ml button').nth(3).click();g.wait_for_timeout(2500);print('momento',S(),g.locator('#ml button').nth(3).get_attribute('aria-pressed'));g.screenshot(path=f'/tmp/f{W}{art}b.png')
            # paso de una parte a la siguiente
            g.evaluate("Z.mover(Z.desde(Z.rp.i+1)-3)");g.wait_for_timeout(1500);i=g.evaluate("Z.rp.i");R=g.evaluate("""async()=>{const o=[];let u=0,t=performance.now();while(performance.now()-t<4500){await new Promise(requestAnimationFrame);o.push([Math.round(performance.now()-t),+Z.ahora().toFixed(2),Z.rv.readyState])}return o}""")
            pl=max((R[k+1][0]-R[k][0]) for k in range(len(R)-1));av=R[-1][1]-R[0][1];print('union',i,'->',g.evaluate('Z.rp.i'),'avance',round(av,2),'en 4.5 s; cuadro mas largo',pl,'ms; min listo',min(x[2] for x in R));assert g.evaluate('Z.rp.i')==i+1 and av>3.6
            g.evaluate("Z.mover(8453)");g.wait_for_timeout(4500);print('final',S());assert g.locator('#cp').get_attribute('aria-label')=='Reproducir'
            g.evaluate("Z.saltar(4098)");g.wait_for_timeout(2500);print('saltar',S(),er);assert not er;g.close()
if __name__=='__main__': probar_completo()
