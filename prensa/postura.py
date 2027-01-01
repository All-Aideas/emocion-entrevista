"""Extensión opcional con los dos archivos .task que ya incluye el proyecto."""
from functools import lru_cache
from pathlib import Path
from threading import Lock
import numpy as np
from .flags import flag, paso
from .equipo import version

_lock = Lock()


@lru_cache(maxsize=1)
@paso
def modelos():
    if not version("mediapipe"):
        return None
    try:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        docs=Path(__file__).resolve().parents[1]/"docs"
        cara=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(docs/"face_landmarker.task")),
            num_faces=6,output_face_blendshapes=True))
        cuerpo=vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(docs/"pose_landmarker_lite.task")),num_poses=6))
        return (lambda foto: mp.Image(image_format=mp.ImageFormat.SRGB,data=np.array(foto))),cara,cuerpo
    except Exception as exc:
        flag(exc,"iniciar gestos")
        return None


@paso
def extraer(rostros,poses):
    caras, cuerpos=[],[]
    for puntos,gestos in zip(rostros.face_landmarks,rostros.face_blendshapes):
        xy=np.clip([[p.x,p.y] for p in puntos],0,1)
        x,y=xy.min(axis=0)
        w,h=np.ptp(xy,axis=0)
        if min(w,h)<.015:
            continue
        valores={p.category_name:p.score for p in gestos}
        sonrisa=(valores.get("mouthSmileLeft",0)+valores.get("mouthSmileRight",0))/2
        caras.append(dict(x=float(x),y=float(y),w=float(w),h=float(h),
                          gestos=dict(apertura=round(valores.get("jawOpen",0),3),sonrisa=round(sonrisa,3))))
    for puntos in poses.pose_landmarks:
        torso={str(i):[round(p.x,3),round(p.y,3)] for i,p in enumerate(puntos)
               if i in (11,12,13,14,15,16,23,24) and (p.visibility or 0)>.5
               and 0<=p.x<=1 and 0<=p.y<=1}
        if len(torso)>=2:
            cuerpos.append(torso)
    return caras,cuerpos


@paso
def plano(foto,motores):
    if not motores:
        return None
    try:
        convertir,cara,cuerpo=motores
        imagen=convertir(foto)
        with _lock:
            return extraer(cara.detect(imagen),cuerpo.detect(imagen))
    except Exception as exc:
        flag(exc,"gestos del plano")
        return None
