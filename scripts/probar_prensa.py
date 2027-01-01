"""Prueba real de Chrome con una señal sintética o un clip de control en inglés."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import wave

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

import numpy as np
from playwright.sync_api import sync_playwright
from prensa.flags import paso
from prensa.servidor import servidor


@paso
def prueba(clip):
    qa=ROOT/"qa"
    qa.mkdir(exist_ok=True)
    if not clip:
        clip=qa/"control.wav"
        t=np.arange(8*16000)/16000
        x=np.sin(t*2*np.pi*180)*np.where(t<6,.06,.42)
        with wave.open(str(clip),"wb") as wav:
            wav.setparams((1,2,16000,0,"NONE",""))
            wav.writeframes((32767*x).astype("<i2").tobytes())
    habla=clip.name!="control.wav"
    with servidor(0) as srv, sync_playwright() as pw:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        url="http://127.0.0.1:%s/"%srv.server_port
        browser=pw.chromium.launch(channel="chrome",headless=True,
            args=["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream",
                  "--auto-accept-this-tab-capture","--autoplay-policy=no-user-gesture-required"])
        print("Chrome",browser.version,flush=True)
        errores=[]
        g=browser.new_page(viewport=dict(width=1360,height=900),locale="es-AR")
        g.on("pageerror",lambda e:errores.append(str(e)))
        g.on("console",lambda m:print(m.type,m.text[:180],flush=True) if m.type in ("warning","error") else None)
        g.goto(url)
        g.wait_for_selector("#iniciar:enabled")
        g.screenshot(path=qa/"inicial.png",full_page=True)
        g.set_viewport_size(dict(width=390,height=844))
        assert g.evaluate("document.documentElement.scrollWidth <= innerWidth")
        g.screenshot(path=qa/"movil.png",full_page=True)
        g.click("#iniciar")
        assert g.is_visible("#aviso")
        g.click('[data-tipo="youtube"]')
        g.fill("#url","https://example.org/video")
        g.click("#abrir")
        assert g.is_visible("#aviso")
        g.click('[data-tipo="archivo"]')
        g.set_viewport_size(dict(width=1360,height=900))
        g.set_input_files("#file",str(clip))
        g.select_option("#idioma","en")
        g.click("summary")
        if habla:
            g.check("#asr")
            g.check("#grabar")
        else:
            g.uncheck("#asr")
        g.click("summary")
        g.click("#iniciar")
        g.wait_for_timeout(2200)
        print("Inicio",g.inner_text("#estado"),g.inner_text("#aviso"),errores,flush=True)
        assert g.is_visible("#parar")
        g.click("#pausar")
        g.wait_for_timeout(200)
        g.click("#pausar")
        g.wait_for_timeout(1200)
        g.screenshot(path=qa/"proceso.png",full_page=True)
        g.wait_for_selector("#json:enabled",timeout=120000)
        g.screenshot(path=qa/"fin.png",full_page=True)
        print("Final",g.inner_text("#estado"),g.inner_text("#aviso"),g.inner_text("#frases"),flush=True)
        extensiones=["json","csv"]+(["webm","srt"] if habla else [])
        for ext in extensiones:
            with g.expect_download(timeout=6500) as desc:
                g.click("#"+ext,timeout=6000)
            desc.value.save_as(qa/("control."+ext))
        d=json.loads((qa/"control.json").read_text(encoding="utf8"))
        assert not d["faltantes"],d["faltantes"]
        assert len(d["voz"])>=5 and (qa/"control.csv").stat().st_size>80
        if habla:
            assert d["planos"] and "water quality" in (qa/"control.srt").read_text(encoding="utf8").lower()
            assert (qa/"control.webm").stat().st_size>300
            ff=shutil.which("ffmpeg") or shutil.which("ffmpeg",path=str(Path.home()/"bin"))
            if ff:
                r=subprocess.run([ff,"-hide_banner","-i",str(qa/"control.webm"),"-f","null","-"],capture_output=True)
                assert r.returncode==0 and b"Video:" in r.stderr and b"Audio:" not in r.stderr
            g.click("#frases button >> nth=0")
            g.wait_for_timeout(500)
            assert "Reproduciendo" in g.inner_text("#estado")
        else:
            assert d["cambios"] and abs(d["cambios"][0]["inicio"]-6)<=1
        for tipo in ("camara","pantalla","sintetica"):
            sintetica=tipo=="sintetica"
            if sintetica:
                # Fuente de laboratorio con señal conocida, sin pedir una cámara física.
                g.evaluate("""()=>{
                  navigator.mediaDevices.getUserMedia=async()=>{
                    const a=new AudioContext(), tone=a.createOscillator(), d=a.createMediaStreamDestination()
                    tone.frequency.value=180
                    tone.connect(d)
                    tone.start()
                    const c=document.createElement('canvas')
                    c.width=480
                    c.height=270
                    const p=c.getContext('2d')
                    setInterval(()=>{
                      p.fillStyle='navy'
                      p.fillRect(0,0,480,270)
                      p.fillStyle='white'
                      p.fillRect(30,30,30,30)
                    },70)
                    window.control=new MediaStream([...c.captureStream(10).getTracks(),...d.stream.getAudioTracks()])
                    return window.control
                  }
                }""")
                tipo="camara"
            g.click('[data-tipo="'+tipo+'"]')
            g.click("summary")
            g.uncheck("#asr")
            g.uncheck("#grabar")
            g.click("summary")
            g.click("#iniciar")
            g.wait_for_timeout(3300)
            print(tipo,g.inner_text("#estado"),g.inner_text("#aviso"),flush=True)
            assert g.is_visible("#parar") and g.inner_text("#tiempo")!="00:00:00"
            if sintetica:
                assert not g.is_visible("#vacio") and g.inner_text("#hz")=="180"
            g.click("#parar")
            g.wait_for_selector("#json:enabled")
            if sintetica:
                assert g.evaluate("window.control.getTracks().every(t=>t.readyState==='ended')")
        assert not errores,errores
        browser.close()
        srv.shutdown()
    print("OK · archivo, pantalla móvil, pausa, descargas, cámara y pestaña de prueba")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--clip",type=Path,help="MP4 de control con la frase water quality")
    prueba(cli.parse_args().clip)
