"""Servidor efímero, sin estado de sesiones ni endpoints para leer rutas o URLs."""
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Lock
from urllib.parse import unquote
import numpy as np

from .equipo import diagnostico, hilos, local
from .caras import detectar
from .postura import modelos
from .idioma import transcribir
from .voz import medir, SR
from .flags import diagnosticar, flag, paso

BASE = Path(__file__).resolve().parent
WEB = BASE/"publico"
RUTAS = {"/"+n:(WEB/n, "text/css" if n.endswith(".css") else "text/javascript")
         for n in ("estudio.js","textos.js","audio.js","informe.js","prensa.css")}
RUTAS["/"] = (WEB/"index.html","text/html")
RUTAS["/flags.js"] = (BASE.parent/"src"/"flags.js","text/javascript")
LIMITES = {"/voz":4*SR, "/caras":400000, "/texto":4*15*SR}
_turno = Lock()


@lru_cache(maxsize=3)
@paso
def cargar(tipo):
    p = local(tipo)
    if not p:
        return None
    if tipo=="voz":
        from faster_whisper import WhisperModel
        return WhisperModel(str(p), device="cpu", compute_type="int8", cpu_threads=hilos(), local_files_only=True)
    if tipo=="edad":
        import onnxruntime as ort
        return ort.InferenceSession(str(p/"onnx/model.onnx"),providers=["CPUExecutionProvider"])
    from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(str(p),local_files_only=True,trust_remote_code=False)
    model = AutoModelForSequenceClassification.from_pretrained(str(p),local_files_only=True,trust_remote_code=False)
    return pipeline("text-classification", model=model, tokenizer=tokenizer,device=-1,
                    truncation=True,max_length=128)


@paso
def procesar(ruta, datos, h):
    if ruta=="/caras":
        return detectar(datos,cargar("edad"),modelos(),completo=True)
    audio=np.frombuffer(datos,dtype="<f4")
    if ruta=="/voz":
        return medir(audio)
    with _turno:
        voz = cargar("voz")
        if voz is None:
            raise RuntimeError("Falta Whisper")
        modelo = cargar("texto") if h.get("X-Modelo")=="1" else None
        if h.get("X-Modelo")=="1" and modelo is None:
            raise RuntimeError("Falta XLM-T")
        return transcribir(voz,audio,h.get("X-Idioma","auto"),unquote(h.get("X-Glosario","")),
                           float(h.get("X-Inicio","0")),modelo)


class Peticion(BaseHTTPRequestHandler):
    timeout=15

    def handle(self):
        try:
            BaseHTTPRequestHandler.handle(self)
        except ConnectionError as exc:
            flag(exc,"cliente desconectado")

    def log_message(self,*args):
        # El servidor base registraría las rutas recibidas.
        return

    def responder(self,codigo,objeto,tipo="application/json"):
        b=objeto if isinstance(objeto,bytes) else json.dumps(objeto,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type",tipo+"; charset=utf-8")
        self.send_header("Content-Length",str(len(b)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'self'; object-src 'none'; base-uri 'none'; "
                         "style-src 'self' 'sha256-mAMZCEWzrg8W+MYg7HpRU4Dx8afsoWXk08fRJUmsPZA='; "
                         "frame-ancestors 'none'; media-src 'self' blob:; worker-src 'self' blob:")
        self.end_headers()
        self.wfile.write(b)

    def permitido(self,datos=False):
        host=f"127.0.0.1:{self.server.server_port}"
        return self.headers.get("Host")==host and (not datos or (
            self.headers.get("Origin")=="http://"+host and self.headers.get("X-Prensa")=="1"))

    @paso
    def do_GET(self):
        if not self.permitido():
            return self.responder(403,{})
        if self.path=="/estado":
            return self.responder(200,diagnostico())
        if self.path=="/favicon.ico":
            return self.responder(204,b"")
        if self.path not in RUTAS:
            return self.responder(404,{})
        p,tipo=RUTAS[self.path]
        self.responder(200,p.read_bytes(),tipo)

    @paso
    def do_POST(self):
        if not self.permitido(True):
            return self.responder(403,{})
        if self.path not in LIMITES:
            return self.responder(404,{})
        if self.headers.get_content_type()!="application/octet-stream":
            return self.responder(415,{})
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<=LIMITES[self.path]:
                return self.responder(413,{})
            datos=self.rfile.read(n)
            if len(datos)!=n:
                raise ValueError("Bloque incompleto")
            resultado=procesar(self.path,datos,self.headers)
        except (ValueError,OSError) as exc:
            flag(exc,"entrada")
            return self.responder(400,{"error":"Revisá la fuente y las opciones.","diagnostico":diagnosticar(exc)})
        except Exception as exc:
            flag(exc,"modelo")
            return self.responder(503,{"error":"Revisá el modelo local y la memoria disponible.","diagnostico":diagnosticar(exc)})
        self.responder(200,resultado)


@paso
def servidor(puerto):
    return ThreadingHTTPServer(("127.0.0.1",puerto),Peticion)
