# QA de la pagina: python3 qa_web.py
from playwright.sync_api import sync_playwright
import pathlib
d=open('../analisis/datos.json').read().replace('<','\\u003c'); c=open('../analisis/chequeo.json').read().replace('<','\\u003c'); s=(open('plantilla.html').read().replace('__DATOS__',d).replace('__CHEQUEO__',c)); pathlib.Path('index.html').write_text(s); pathlib.Path('../docs/index.html').write_text(s)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); er=[]
    for W,H,esq in ((390,844,'dark'),(1240,900,'light')):
        g=b.new_page(viewport=dict(width=W,height=H),color_scheme=esq); g.on('pageerror',lambda e:er.append(str(e))); g.goto('file://'+str(pathlib.Path('index.html').resolve()),wait_until='domcontentloaded'); g.wait_for_timeout(1200)
        assert g.evaluate('document.documentElement.scrollWidth<=innerWidth'),'desborda'
        assert g.locator('#g circle').count()==12 and g.locator('#pk .fila').count()==12 and g.locator('#pg .fila').count()==8
        g.locator('#pk .fila').nth(6).click(); assert g.locator('#vR').inner_text()=='88' and '2:17:35' in g.locator('#donde').inner_text() and 't=8251s' in g.locator('#yt').get_attribute('href')
        assert g.locator('.ck').count()==14 and g.locator('.ck a[href^=http]').count()==14; g.locator('[data-c=Rosemblat]').click(); assert g.locator('.ck').count()==4; g.locator('.ck button').first.click(); assert '0:11:47' in g.locator('#donde').inner_text(); g.locator('[data-c=""]').click()
        g.locator('[data-p=Milei]').click(); assert g.locator('[data-p=Milei]').get_attribute('aria-pressed')=='true'
        t0=g.locator('#donde').inner_text(); g.locator('#play').click(); g.wait_for_timeout(2300); g.locator('#play').click(); assert g.locator('#donde').inner_text()!=t0
        for i in range(4): g.locator('#rap button').nth(i).click()
        r=g.locator('#log').inner_text(); assert 'undefined' not in r and 'NaN' not in r; assert not g.locator('#fq').is_visible()
        g.screenshot(path=f'v{W}.png',full_page=True)
        if W==390: print(r)
        g.close()
        # bot con un Claude simulado
        g=b.new_page(); g.add_init_script("window.claude={use:async()=>async(t,o)=>{window._p=t;o.onText({text:'ok'});return{text:'respuesta de prueba'}}}"); g.goto('file://'+str(pathlib.Path('index.html').resolve()),wait_until='domcontentloaded'); g.fill('#q','¿tema?'); g.click('#fq button'); g.wait_for_timeout(300)
        assert 'respuesta de prueba' in g.locator('#log').inner_text() and 'ANDIS' in g.evaluate('_p') and 'Migraciones' in g.evaluate('_p'); g.close()
    # video: reproductor simulado, servido por http
    import http.server,threading,functools
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory='../docs')); threading.Thread(target=sv.serve_forever,daemon=True).start()
    falso="window.YT={Player:function(d,o){let t=0,s=2;window._y=this;this.getPlayerState=()=>s;this.getCurrentTime=()=>t;this.seekTo=x=>t=x;this.playVideo=()=>{s=1;o.events.onStateChange({data:1})};this.pauseVideo=()=>{s=2;o.events.onStateChange({data:2})};window._id=o.videoId;setTimeout(()=>o.events.onReady(),20)}};onYouTubeIframeAPIReady()"
    g=b.new_page(); g.on('pageerror',lambda e:er.append(str(e))); g.route('**/iframe_api',lambda r:r.fulfill(body=falso,content_type='text/javascript')); g.goto(f'http://127.0.0.1:{sv.server_port}/',wait_until='domcontentloaded'); g.wait_for_timeout(500)
    assert g.locator('#cine').is_visible() and g.evaluate('_id')=='lRtb_E_ve3k'
    g.locator('#pk .fila').nth(1).click(); assert g.evaluate('_y.getCurrentTime()')==3059 and g.locator('#play').inner_text()=='Pausar'
    g.evaluate('_y.seekTo(6000)'); g.wait_for_timeout(600); assert '1:40:00' in g.locator('#donde').inner_text(); g.locator('#play').click(); assert g.evaluate('_y.getPlayerState()')==2; g.close()
    assert not er,er; print('QA web ok')
