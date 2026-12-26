"""Rastreo de la entrevista completa, 6 veces por segundo y por tramos de 5 minutos (se puede cortar y seguir).
  python completo.py rastrear VIDEO SALIDA RESTO DE     p. ej. 0 2 y 1 2 en dos procesos
El video no se incluye en el repo."""
import pickle, pathlib, subprocess, sys, time
import numpy as np
from rastreo import W, H, analizar, modelos
def cuadros(video, ini, dur):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "1", "-ss", str(ini), "-i", video, "-t", str(dur), "-an", "-vf", f"select='not(mod(n,5))',scale={W}:{H}", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); k = 0
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3: yield ini + k / 6, np.frombuffer(b, "uint8").reshape(H, W, 3); k += 1
if __name__ == "__main__":
    _, _, video, sal, r, de = sys.argv; sal = pathlib.Path(sal); sal.mkdir(parents=True, exist_ok=True); det, pose = modelos()
    for a in list(range(0, 8455, 300))[int(r)::int(de)]:
        f = sal / f"r{a:04d}.pkl"
        if f.exists(): continue
        t0, out = time.time(), []
        for t, im in cuadros(video, a, min(300, 8454.7 - a)):
            res, _ = analizar(det, pose, im)
            out.append((round(t, 3), [dict(q=x["q"], c=np.float32(x["c"]), l=float(x["l"]), p=np.float32(x["p"]), v=np.float32(x["v"]), cara=x["cara"] and dict(p=np.float32(x["cara"]["p"]), m=x["cara"]["m"])) for x in res]))
        pickle.dump(out, open(f, "wb")); print(f"[OK] {a//60} min, {len(out)} cuadros, {time.time()-t0:.0f} s", flush=True)
