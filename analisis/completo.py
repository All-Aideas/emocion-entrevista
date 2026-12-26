"""Prepara la entrevista completa para la pagina, con el rastreo encima.
  python analisis/completo.py VIDEO [PROCESOS]
Deja el resultado en docs/completo/. Los archivos intermedios quedan en salida/, asi se puede cortar y seguir.
Necesita ffmpeg y `pip install -r requirements-rastreo.txt`. El video no se incluye en el repo."""
import pathlib, pickle, re, subprocess, sys, time
import numpy as np
from rastreo import W, H, analizar, modelos
RAIZ = pathlib.Path(__file__).resolve().parent.parent; SAL = RAIZ / "salida"; DUR = 8454.7

def cuadros(video, ini, dur):
    """Uno de cada 5 cuadros: 6 por segundo en un video de 30."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "1", "-ss", str(ini), "-i", video, "-t", str(dur), "-an", "-vf", f"select='not(mod(n,5))',scale={W}:{H}",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    k = 0
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3:
        yield ini + k / 6, np.frombuffer(b, "uint8").reshape(H, W, 3); k += 1

def rastrear(video, resto, de):
    """Tramos de 5 minutos; cada proceso hace uno de cada `de`."""
    det, pose = modelos()
    for a in list(range(0, 8455, 300))[resto::de]:
        f = SAL / f"r{a:04d}.pkl"
        if f.exists(): continue
        t0, out = time.time(), []
        for t, im in cuadros(video, a, min(300, DUR - a)):
            res, _ = analizar(det, pose, im)
            out.append((round(t, 3), [dict(q=x["q"], c=np.float32(x["c"]), l=float(x["l"]), p=np.float32(x["p"]), v=np.float32(x["v"]),
                                           cara=x["cara"] and dict(p=np.float32(x["cara"]["p"]), m=x["cara"]["m"])) for x in res]))
        pickle.dump(out, open(f, "wb")); print(f"[OK] rastreo desde el minuto {a//60}: {len(out)} cuadros, {time.time()-t0:.0f} s", flush=True)

def medir(video):
    """Donde se puede cortar el video (cuadros clave), donde cambia la camara y el volumen."""
    print("[INICIO] cortes y volumen", flush=True); lee = lambda c: subprocess.run(c, check=True, capture_output=True, text=True)
    k = lee(["ffprobe", "-v", "error", "-select_streams", "v", "-skip_frame", "nokey", "-show_entries", "frame=pts_time", "-of", "csv=p=0", video]).stdout
    (SAL / "keys.txt").write_text(k.replace(",", ""))
    c = lee(["ffmpeg", "-i", video, "-an", "-vf", "scale=160:90,select='gt(scene,0.25)',showinfo", "-f", "null", "-"]).stderr
    (SAL / "cortes.txt").write_text("\n".join(re.findall(r"pts_time:([0-9.]+)", c)))
    lee(["ffmpeg", "-v", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", str(SAL / "a.raw")]); print("[OK] cortes y volumen", flush=True)

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    video = str(pathlib.Path(sys.argv[1]).resolve()); SAL.mkdir(exist_ok=True)
    if len(sys.argv) == 4: rastrear(video, int(sys.argv[2]), int(sys.argv[3])); sys.exit()   # uso interno: un proceso
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 2; print(f"[INICIO] rastreo en {n} procesos", flush=True)
    P = [subprocess.Popen([sys.executable, __file__, video, str(i), str(n)]) for i in range(n)]
    if any([p.wait() for p in P]): sys.exit("[ROTO] rastreo: volve a ejecutar el mismo comando y sigue desde donde quedo")
    medir(video); subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "armar_completo.py"), video, str(SAL), str(RAIZ / "docs" / "completo")], check=True)
