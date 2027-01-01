"""Rastreo de rostros y cuerpos sobre el archivo de la entrevista (MediaPipe, CPU).
  python rastreo.py momentos VIDEO SALIDA   clips con el rastreo de los momentos clave (rastreo.json y clips/)
  python rastreo.py todo VIDEO SALIDA       gestos de toda la entrevista, 2 por segundo (gestos.json)
El video no se incluye en el repo. No hay reconocimiento facial: en el plano general Milei se sienta a la izquierda; en los demas, camisa celeste o ropa oscura."""
import base64, json, os, pathlib, subprocess, sys, time
import cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from nucleo import paso, programa
DOCS = pathlib.Path(__file__).parent.parent / "docs"; W, H, ENT = 640, 360, 4095
@paso
def modelos():
    b = lambda f: BaseOptions(model_asset_path=str(DOCS / f))
    det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=b("face_landmarker.task"), num_faces=1, min_face_detection_confidence=.4, output_face_blendshapes=True))
    pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=b("pose_landmarker_lite.task"), num_poses=2, min_pose_detection_confidence=.4)); return det, pose
im = lambda a: mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(a))
def cuadros(video, ini, dur, fps):
    p = subprocess.Popen([programa("ffmpeg"), "-v", "error", "-ss", str(ini), "-i", video] + (["-t", str(dur)] if dur else []) + ["-vf", f"fps={fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    k = 0
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3: yield ini + k / fps, np.frombuffer(b, "uint8").reshape(H, W, 3); k += 1
def zona(det, a, cx, cy, l):
    """Amplia la zona de una cabeza y busca los 478 puntos. Devuelve puntos en 0-1 del cuadro."""
    l = max(40, int(l)); x, y = int(cx - l / 2), int(cy - l / 2); z = np.zeros((l, l, 3), "uint8") + 34
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + l), min(H, y + l)
    if x1 <= x0 or y1 <= y0: return None
    z[y0 - y:y1 - y, x0 - x:x1 - x] = a[y0:y1, x0:x1]; r = det.detect(im(cv2.resize(z, (384, 384), interpolation=cv2.INTER_CUBIC)))
    if not r.face_landmarks: return None
    p = np.array([[(x + q.x * l) / W, (y + q.y * l) / H] for q in r.face_landmarks[0]]); g = {c.category_name: c.score for c in r.face_blendshapes[0]}; s = lambda *n: sum(g.get(k, 0) for k in n) / 2
    m = dict(jaw=g.get("jawOpen", 0), ceno=s("browDownLeft", "browDownRight"), cejas=g.get("browInnerUp", 0), son=s("mouthSmileLeft", "mouthSmileRight"), lab=s("mouthPressLeft", "mouthPressRight"),
             mx=s("eyeLookOutLeft", "eyeLookInRight") - s("eyeLookInLeft", "eyeLookOutRight"), my=s("eyeLookUpLeft", "eyeLookUpRight") - s("eyeLookDownLeft", "eyeLookDownRight"), ojo=s("eyeBlinkLeft", "eyeBlinkRight"))
    return dict(p=p, m=m)
def ropa(a, x, y0, l):
    """Camisa celeste debajo del menton -> Milei; torso oscuro sin celeste -> Rosemblat."""
    r = a[int(max(0, y0)):int(min(H, y0 + l * .7)), int(max(0, x - l * .45)):int(min(W, x + l * .45))].reshape(-1, 3).astype(int)
    if len(r) < 60: return ""
    c = ((r[:, 2] > 95) & (r[:, 2] - r[:, 0] > 22) & (r[:, 2] >= r[:, 1])).mean(); return "M" if c > .05 else "R" if (r.max(1) < 80).mean() > .45 else ""
def analizar(det, pose, a, previos=()):
    r = pose.detect(im(a)); C = []
    for q in r.pose_landmarks:
        p = np.array([[k.x, k.y] for k in q]); v = np.array([k.visibility for k in q])
        if max(v[11], v[12]) < .4: continue
        c = p[:11].mean(0) * [W, H]; an = abs(p[11, 0] - p[12, 0]) * W; al = abs(p[11:13, 1].mean() * H - c[1]); l = max(an * .8, al * 1.2, np.ptp(p[:11, 0]) * W * 1.6)
        if any(abs(c[0] - k["c"][0]) < W * .07 for k in C): continue
        C.append(dict(c=c, l=l, p=p, v=v))
    C.sort(key=lambda k: k["c"][0]); dos = len(C) == 2 and abs(C[0]["c"][0] - C[1]["c"][0]) > W * .3; out = []
    for i, k in enumerate(C):
        f = zona(det, a, *k["c"], k["l"] * 1.9) or zona(det, a, k["c"][0], k["c"][1], k["l"] * 2.8); y = k["c"][1] + k["l"] * .5
        if f: y = f["p"][152, 1] * H
        out.append(dict(q="MR"[i] if dos else ropa(a, k["c"][0], y, k["l"]), cara=f, **k))
    return out, dos
def emp(p): return base64.b64encode(np.round(np.clip(p, -4, 4) * ENT).astype("<i2").tobytes()).decode()
CM = ["jaw", "ceno", "cejas", "son", "lab", "mx", "my"]
def fila(res):
    c, h, u = [], [], []
    for r in res:
        if r["cara"]: c.append(dict(q=r["q"], p=emp(r["cara"]["p"]), m=[round(100 * r["cara"]["m"][n]) for n in CM], fb=None, pr=None))
        else:
            x, y = r["c"] / [W, H]; lx, ly = r["l"] / W, r["l"] / H; h.append(dict(q=r["q"], p=emp(r["p"][:11]), b=[round(ENT * k) for k in (x - lx / 2, x + lx / 2, y - ly * .62, y + ly * .55)]))
        u.append(dict(p=emp(r["p"]), v="".join("1" if k > .5 else "0" for k in r["v"])))
    return dict(c=c, h=h, u=u)
@paso
def rastrear_momentos(video, sal, lista):
    det, pose = modelos()
    (sal / "clips").mkdir(exist_ok=True); tr = []
    for i, (t, n, a, d) in enumerate(json.load(open(lista))):
        fr, t0 = [], time.time()
        for k, (s, im_) in enumerate(cuadros(video, a, d, 12)): r, _ = analizar(det, pose, im_); fr.append(dict(d=round(k * 1000 / 12), t=round(s, 2), **fila(r)))
        subprocess.run([programa("ffmpeg"), "-v", "error", "-y", "-ss", str(a), "-i", video, "-t", str(d), "-c:v", "libx264", "-crf", "24", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(sal / "clips" / f"{i:02d}.mp4")], check=True)
        tr.append(dict(n=n, t=t, v=f"clips/{i:02d}.mp4", a=a, fr=fr)); q = [c["q"] for f in fr for c in f["c"]]; print(f"[OK] {i:02d} {n} {len(fr)} cuadros, caras M {q.count('M')} R {q.count('R')} ? {q.count('')}, cabezas {sum(len(f['h']) for f in fr)}, {time.time()-t0:.0f} s", flush=True)
    json.dump(dict(v=2, tramos=tr), open(sal / "rastreo.json", "w"), separators=(",", ":"))
@paso
def rastrear_todo(video, sal, ini=0, dur=None):
    det, pose = modelos()
    G, t0 = [], time.time()
    for k, (s, a) in enumerate(cuadros(video, ini, dur, 2)):
        res, dos = analizar(det, pose, a)
        for r in res: G.append([round(s, 1), r["q"], int(dos), round(100 * (np.ptp(r["cara"]["p"][:, 0]))) if r["cara"] else 0] + ([round(100 * r["cara"]["m"][n]) for n in CM + ["ojo"]] if r["cara"] else []))
        if k % 1200 == 0: print(f"[OK] {s/60:.0f} min, {time.time()-t0:.0f} s", flush=True)
    json.dump(G, open(sal / f"gestos_{int(ini)}.json", "w"), separators=(",", ":"))
if __name__ == "__main__":
    que, video, sal = sys.argv[1:4]; sal = pathlib.Path(sal); sal.mkdir(parents=True, exist_ok=True)
    if que == "momentos": rastrear_momentos(video, sal, sys.argv[4])
    else: rastrear_todo(video, sal, *map(float, sys.argv[4:6]))
