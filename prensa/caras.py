"""Las predicciones solo generan avisos. Ninguna permite quitar la protección."""
import io
from functools import lru_cache
from threading import Lock
import numpy as np
from PIL import Image
from .flags import flag, paso
from .postura import plano

_lock = Lock()


@lru_cache(maxsize=1)
@paso
def detector():
    from skimage.feature import Cascade
    from skimage.data import lbp_frontal_face_cascade_filename
    return Cascade(lbp_frontal_face_cascade_filename())


@paso
def riesgo(recorte, red):
    if red is None:
        return "sin estimar"
    try:
        x = np.array(recorte.resize((224,224)), dtype=np.float32)/255
        x = (x - [.485,.456,.406])/[.229,.224,.225]
        logits = np.asarray(red.run(None, {"pixel_values": x.transpose(2,0,1)[None].astype("float32")})[0][0])
        if logits.shape != (9,) or not np.isfinite(logits).all():
            raise ValueError("Salida inesperada")
        p = np.exp(logits-logits.max())
        p /= p.sum()
        # Un chico puede repartirse entre 3-9 y 10-19 sin que ningún grupo llegue a la mitad.
        if p[:3].sum() >= .5:
            return "posible menor"
        if p.max() < .5:
            return "incierto"
        if p[:3].sum() >= .15:
            return "posible menor"
        return "protegido" if p[4:].sum() >= .85 else "incierto"
    except Exception as error:
        flag(error, "edad")
        return "sin estimar"


@paso
def detectar(jpeg, red, motores=None, completo=False):
    with Image.open(io.BytesIO(jpeg),formats=["JPEG"]) as foto:
        w,h = foto.size
        if not (32<=w<=640 and 32<=h<=640):
            raise ValueError("Tamaño fuera de rango")
        rgb = foto.convert("RGB")
    resultado=plano(rgb,motores)
    if resultado is not None and resultado[0]:
        caras, cuerpos = resultado
        for caja in caras:
            cx,cy=(caja["x"]+caja["w"]/2)*w,(caja["y"]+caja["h"]/2)*h
            margen=max(caja["w"]*w,caja["h"]*h)*.8
            caja["estado"]=riesgo(rgb.crop((cx-margen,cy-margen,cx+margen,cy+margen)),red)
        return dict(caras=caras,cuerpos=cuerpos,motor="mediapipe") if completo else caras
    with _lock:
        caras = detector().detect_multi_scale(np.asarray(rgb), scale_factor=1.2,
                 step_ratio=1, min_size=(32,32), max_size=(min(w,h),)*2)
    out = []
    for f in caras[:12]:
        x, y = int(f["c"]), int(f["r"])
        lado = max(f["width"],f["height"])
        borde = round(lado*.3)
        zona = rgb.crop((x-borde,y-borde,x+lado+borde,y+lado+borde))
        out.append(dict(x=x/w,y=y/h,w=lado/w,h=lado/h,estado=riesgo(zona,red)))
    return dict(caras=out,cuerpos=resultado[1] if resultado else [],motor="lbp") if completo else out
