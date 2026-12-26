"""Procesa una vez el video sincronizado. No hace reconocimiento de identidad."""
import cv2, mediapipe as mp, numpy as np, pathlib, sys, json, hashlib, os
from mediapipe.tasks.python import vision
root=pathlib.Path(__file__).resolve().parent.parent/'docs'
src=root/'entrevista.mp4'
dst=root/'puntos'
dst.mkdir(exist_ok=True)
model=root/'face_landmarker.task'
with src.open('rb') as f: key=hashlib.file_digest(f,'sha256').hexdigest()
meta=dst/'indice.json'
def activar():
 (root/'vistas.js').write_text('window.VISTAS_PRECALCULADAS = true;\n')
previous=json.loads(meta.read_text()) if meta.exists() else {}
parts=(previous.get('count',0)+119)//120
if previous.get('sha256')==key and parts and all((dst/f'{i}.json').is_file() for i in range(parts)):
 activar()
 print('Ya procesado'); sys.exit()
cap=cv2.VideoCapture(str(src))
fps=cap.get(cv2.CAP_PROP_FPS)
if not fps: raise ValueError('Video ilegible')
edges=sorted(set(tuple(sorted(e)) for e in mp.solutions.face_mesh.FACEMESH_TESSELATION))
outline=list(mp.solutions.face_mesh.FACEMESH_CONTOURS)
opts=vision.FaceLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(model)),running_mode=vision.RunningMode.VIDEO,num_faces=2,min_face_detection_confidence=.35)
def save(name,obj):
 tmp=dst/(name+'.tmp')
 tmp.write_text(json.dumps(obj,separators=(',',':')))
 os.replace(tmp,dst/name)
if abs(cap.get(cv2.CAP_PROP_FRAME_COUNT)/fps-8455)>10:
 raise ValueError('La duración no coincide con la entrevista de 8455 segundos')
(root/'vistas.js').write_text('window.VISTAS_PRECALCULADAS = false;\n')
samples=0
seen=0
i=0
rate=12
with vision.FaceLandmarker.create_from_options(opts) as det:
 while cap.grab():
  t=i/fps
  i+=1
  if t+0.5/fps<samples/rate: continue
  ok,frame=cap.retrieve()
  if not ok: raise RuntimeError('Fotograma ilegible')
  if frame.shape[1]>1280: frame=cv2.resize(frame,(1280,round(frame.shape[0]*1280/frame.shape[1])))
  image=mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
  faces=det.detect_for_video(image,round(t*1000)).face_landmarks
  if samples%(rate*10)==0: chunk=[]
  row=[]
  for face in sorted(faces,key=lambda f:f[1].x):
   row.append([round(v*4096) for p in face[:468] for v in (p.x,p.y)])
  chunk.append(row)
  seen+=bool(row)
  samples+=1
  if samples%(rate*10)==0: save(str(samples//(rate*10)-1)+'.json',chunk)
 if samples%(rate*10): save(str(samples//(rate*10))+'.json',chunk)
if not seen: raise RuntimeError('No se detectaron caras')
if abs(i-cap.get(cv2.CAP_PROP_FRAME_COUNT))>fps: raise RuntimeError('Lectura incompleta')
save('indice.json',dict(sha256=key,rate=rate,count=samples,edges=edges,outline=outline,duration=i/fps))
print('Muestras con rostro',seen,'de',samples)

activar()
