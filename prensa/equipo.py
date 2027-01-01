"""Chequeo local. Solo --preparar y las opciones explícitas descargan modelos."""
import ctypes
import importlib.metadata as md
import os
from pathlib import Path
import re
import shutil
import sys
from .flags import flag, paso

CACHE = Path.home()/".cache"/"huggingface"/"hub"
MODELOS = {
    "voz": ["Systran/faster-whisper-"+v for v in ("small","base","medium","tiny")],
    "edad": ["tinylens/age-classifier-small"],
    "texto": ["cardiffnlp/twitter-xlm-roberta-base-sentiment"]
}
MODULOS = ("numpy","faster-whisper","ctranslate2","Pillow","scikit-image","onnxruntime","huggingface-hub","av")


@paso
def version(nombre):
    try:
        return md.version(nombre)
    except md.PackageNotFoundError:
        return None


@paso
def ram():
    try:
        if sys.platform=="win32":
            datos=(ctypes.c_uint64*8)()
            datos[0]=64
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(datos):
                return tuple(round(datos[i]/2**30,1) for i in (1,2))
        elif sys.platform.startswith("linux"):
            mem = {a.split(":")[0]:int(a.split()[1]) for a in Path("/proc/meminfo").read_text().splitlines()
                   if a.startswith(("MemTotal:","MemAvailable:"))}
            return tuple(round(mem[k]/2**20,1) for k in ("MemTotal","MemAvailable"))
        elif sys.platform=="darwin":
            import subprocess
            return round(int(subprocess.check_output(["sysctl","-n","hw.memsize"]))/2**30,1), None
    except (OSError,ValueError,KeyError,AttributeError) as exc:
        flag(exc,"consultar RAM")
    return None,None


@paso
def local(tipo):
    for repo in MODELOS[tipo]:
        base = CACHE/("models--"+repo.replace("/","--"))
        requerido = {"voz":("config.json","model.bin","tokenizer.json","vocabulary.txt"),
                    "edad":("onnx/model.onnx",),"texto":("config.json","sentencepiece.bpe.model")}[tipo]
        for carpeta in sorted((base/"snapshots").glob("*"),reverse=True):
            if not all((carpeta/f).is_file() and (carpeta/f).stat().st_size for f in requerido):
                continue
            if tipo=="texto" and not any((carpeta/f).is_file() for f in ("pytorch_model.bin","model.safetensors")):
                continue
            return carpeta
    return None


@paso
def diagnostico():
    versiones = {k:version(k) for k in (*MODULOS,"transformers","torch","sentencepiece","mediapipe")}
    faltan = [k for k in MODULOS if not versiones[k]]
    incompatibles = []
    for linea in (Path(__file__).resolve().parents[1]/"requirements-prensa.txt").read_text(encoding="utf8").splitlines():
        if not linea or linea.startswith("#"):
            continue
        nombre = re.split("[>=<]",linea)[0]
        if not versiones.get(nombre):
            continue
        for op, esperado in re.findall(r"(>=|==|<)([0-9.]+)",linea):
            limite=tuple(int(v) for v in esperado.split("."))
            instalada=tuple(int(v) for v in re.findall(r"\d+",versiones[nombre]))[:len(limite)]
            if not {">=":instalada>=limite,"==":instalada==limite,"<":instalada<limite}[op]:
                incompatibles.append(nombre)
                break
    cpu = os.cpu_count() or 1
    total, libre = ram()
    disco = round(shutil.disk_usage(Path.home()).free/2**30,1)
    avisos = []
    compatible = (3,10)<=sys.version_info[:2]<=(3,13) and sys.maxsize>2**32
    if not compatible:
        avisos.append("Usá Python de 64 bits entre 3.10 y 3.13. Se recomienda 3.12.")
    if incompatibles:
        avisos.append("Revisá las versiones de "+", ".join(incompatibles)+".")
    if cpu<4 or (total and total<8) or (libre is not None and libre<2):
        avisos.append("Pocos recursos disponibles. Cerrá otras aplicaciones o usá solo voz acústica.")
    if disco<3:
        avisos.append("Liberá espacio antes de descargar modelos. Se recomiendan 3 GB libres.")
    modelos = {}
    for tipo in MODELOS:
        p = local(tipo)
        if tipo=="texto" and not all(versiones[k] for k in ("transformers","torch","sentencepiece")):
            p=None
        if tipo=="voz" and not versiones["faster-whisper"]:
            p=None
        modelos[tipo] = {"modelo":p.parents[1].name[8:].replace("--","/"),"revision":p.name} if p else None
    if not modelos["voz"]:
        avisos.append("Falta el modelo de subtítulos. Ejecutá python iniciar.py --preparar.")
    if not modelos["edad"]:
        avisos.append("Edad sin estimar. La vista sigue protegida.")
    return dict(python=sys.version.split()[0],versiones=versiones,cpu=cpu,ram_gb=total,libre_gb=libre,
                disco_gb=disco,ffmpeg=bool(shutil.which("ffmpeg") or shutil.which("ffmpeg",path=str(Path.home()/"bin"))),
                ffprobe=bool(shutil.which("ffprobe")),faltan=faltan,incompatibles=incompatibles,
                listo=compatible and not faltan and not incompatibles,
                avisos=avisos,**modelos)


@paso
def preparar(tipo):
    if local(tipo):
        return
    from huggingface_hub import snapshot_download
    if tipo=="texto":
        import transformers, sentencepiece, torch
    opciones = {"edad":["onnx/model.onnx"],"voz":["model.bin","*.json","vocabulary.*"],
                "texto":["*.json","sentencepiece.bpe.model","model.safetensors","pytorch_model.bin"]}
    snapshot_download(repo_id=MODELOS[tipo][0], cache_dir=CACHE, allow_patterns=opciones[tipo],
                      token=False, max_workers=2)
    if not local(tipo):
        raise RuntimeError("Descarga incompleta")
