"""Une el rastreo completo y corta el video en partes de un minuto, sin volver a comprimirlo. Lo llama completo.py.
  python armar_completo.py VIDEO INTERMEDIOS DESTINO
Cada cara: 478 puntos en 128 niveles por eje, relativos a su recuadro, como diferencia con el cuadro anterior y comprimidos (z). Los cortes de camara van en x para no mezclar dos planos."""
import base64, gzip, json, pathlib, pickle, subprocess, sys
import numpy as np
from nucleo import paso, programa
from rastreo import CM, ENT, W, H
FIN = 8454.8
def p8(p):
    a, b = p.min(0), p.max(0); return [round(float(v) * ENT) for v in (*a, *b)], base64.b64encode((np.round((p - a) / np.maximum(b - a, 1e-6) * 127).astype("uint8") * 2).tobytes()).decode()
def empaca(fr):
    """Junta los puntos de todos los cuadros en orden, como diferencia con la ultima pose del mismo tipo y persona, y los comprime."""
    ant, B = {}, []
    for f in fr:
        for g in "chu":
            for i, o in enumerate(f[g]):
                v = np.frombuffer(base64.b64decode(o.pop("k")), "uint8"); k = g + (o.get("q") or str(i)); a = ant.get(k); B.append(v if a is None else v - a); ant[k] = v
    return base64.b64encode(gzip.compress(np.concatenate(B).tobytes() if B else b"", 9, mtime=0)).decode()
def fila(res):
    c, h, u = [], [], []
    for r in res:
        if not r["q"] and not r["cara"]: continue   # figura sin cara ni ropa reconocible (la placa de apertura): no es ninguno de los dos
        if r["cara"]: b, p = p8(r["cara"]["p"]); c.append(dict(q=r["q"], b=b, k=p, m=[round(100 * float(r["cara"]["m"][n])) for n in CM]))
        else:
            x, y = r["c"] / [W, H]; lx, ly = r["l"] / W, r["l"] / H; e, p = p8(r["p"][:11]); h.append(dict(q=r["q"], e=e, k=p, b=[round(ENT * float(k)) for k in (x - lx / 2, x + lx / 2, y - ly * .62, y + ly * .55)]))
        # hombros y brazos: alcanza con los 33 puntos
        e, p = p8(np.clip(r["p"], -3, 3)); u.append(dict(b=e, k=p, v="".join("1" if k > .5 else "0" for k in r["v"])))
    return dict(c=c, h=h, u=u)
def cortar(keys, vol, fin=FIN):
    """Donde empieza cada parte, de alrededor de un minuto."""
    ini = [0.0]
    while fin - ini[-1] > 85:
        k = keys[(keys > ini[-1] + 42) & (keys < ini[-1] + 75)]; ini.append(float(min(k, key=vol)))   # corta en el momento mas silencioso
    return ini
def sin_huecos(R, T):
    """Que cuadros quedan: saca los vacios de los huecos de hasta 1 segundo."""
    lleno = np.array([any(x["q"] or x["cara"] for x in r) for _, r in R]); val = np.flatnonzero(lleno); return [k for k in range(len(R)) if lleno[k] or (j := np.searchsorted(val, k)) in (0, len(val)) or T[val[j]] - T[val[j - 1]] > 1.2]
@paso
def armar_partes(video, C, O):
    O.mkdir(parents=True, exist_ok=True)
    keys = np.array([float(x) for x in open(C / "keys.txt") if x.strip()]); cam = np.array(sorted({round(float(x), 3) for x in open(C / "cortes.txt")}))
    a = np.fromfile(C / "a.raw", "<i2").astype("f4"); n = 1600; e = np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1)); vol = lambda t: e[max(0, int(t * 5) - 1):int(t * 5) + 2].mean()
    ini = cortar(keys, vol)
    fin = ini[1:] + [FIN]; I = []
    subprocess.run([programa("ffmpeg"), "-v", "error", "-y", "-i", video, "-map", "0:v:0", "-map", "0:a:0", "-c", "copy", "-f", "segment", "-segment_times", ",".join(f"{x - .01:.3f}" for x in ini[1:]), "-reset_timestamps", "1", "-segment_format", "mp4", "-segment_format_options", "movflags=+faststart", str(O / "v%03d.mp4")], check=True)
    R = [z for f in sorted(C.glob("r*.pkl")) for z in pickle.load(open(f, "rb"))]; T = np.array([z[0] for z in R]); assert (np.diff(T) > 0).all() and np.diff(T).max() < .4, np.diff(T).max()
    # huecos de hasta 1 s sin nadie detectado: se sacan y la pagina une la pose anterior con la siguiente
    quedan = sin_huecos(R, T)
    print("[OK] huecos cortos unidos:", len(R) - len(quedan)); R = [R[k] for k in quedan]; T = T[quedan]
    for i, (x, y) in enumerate(zip(ini, fin)):
        fr = [dict(d=round((t - x) * 1000), t=round(t, 2), **fila(r)) for t, r in R[max(0, np.searchsorted(T, x) - 1):np.searchsorted(T, y) + 1]]
        z = empaca(fr); json.dump(dict(a=x, z=z, x=[round((c - x) * 1000) for c in cam if x < c < y], fr=fr), open(O / f"r{i:03d}.json", "w"), separators=(",", ":")); I.append([round(x, 3), round(y - x, 3)])
    mom = [[t, n] for t, n, *_ in json.load(open(pathlib.Path(__file__).parent / "momentos.json"))]
    json.dump(dict(v=3, dur=FIN, partes=I, mom=mom), open(O / "indice.json", "w"), separators=(",", ":"))
    assert len(list(O.glob("v*.mp4"))) == len(I), (len(list(O.glob("v*.mp4"))), len(I))
    q = [c["q"] for _, r in R for c in r if c["cara"]]; print("[OK] partes", len(I), "caras M", q.count("M"), "R", q.count("R"), "?", q.count(""), "MB video", sum(f.stat().st_size for f in O.glob("v*")) // 10**6, "MB rastreo", sum(f.stat().st_size for f in O.glob("r*")) // 10**6)
if __name__ == "__main__": armar_partes(sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
