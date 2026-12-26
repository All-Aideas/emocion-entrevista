"""Nucleo de calculo: sin GPU ni modelos, se prueba solo."""
import functools, json, subprocess, time
import numpy as np, pandas as pd

def paso(f):
    """Flag visible: muestra hasta donde se ejecuto y donde se rompio."""
    @functools.wraps(f)
    def g(*a, **k):
        t = time.time(); print(f"[INICIO] {f.__name__}", flush=True)
        try: r = f(*a, **k)
        except Exception as e:
            print(f"[ROTO]   {f.__name__}: {type(e).__name__}: {e}", flush=True); raise
        print(f"[OK]     {f.__name__} ({time.time()-t:.1f}s)", flush=True); return r
    return g

@paso
def extraer_audio(video, wav, inicio=0, dur=None):
    c = ["ffmpeg", "-v", "error", "-y", "-ss", str(inicio), "-i", video]
    if dur: c += ["-t", str(dur)]
    subprocess.run(c + ["-vn", "-ac", "1", "-ar", "16000", wav], check=True); return wav

def tramo(url):
    """'.../1110322-1120254.mp3' -> (1110.322, 1120.254) segundos."""
    a, b = url.split("?")[0].rsplit("/", 1)[1].removesuffix(".mp3").split("-")
    return int(a) / 1000, int(b) / 1000

@paso
def armar_linea(fragmentos, sr=16000):
    """[(ini, fin, muestras)] -> audio continuo, cada fragmento en su lugar exacto."""
    x = np.zeros(int(max(f[1] for f in fragmentos) * sr) + sr, dtype="float32"); lleno = np.zeros(len(x), bool)
    for a, b, y in sorted(fragmentos, key=lambda f: f[0]):
        i = int(a * sr); y = y[:int((b - a) * sr)]; x[i:i + len(y)] = y; lleno[i:i + len(y)] = True
    ini = int(min(f[0] for f in fragmentos) * sr); print(f"  audio cubierto: {lleno[ini:-sr].mean():.1%} de {len(x)/sr/60:.1f} min")
    return x, float(lleno[ini:-sr].mean())

def partes(frases):
    """Texto de Chequeado -> [(quien, texto)] segun las etiquetas 'Nombre: '."""
    import re
    out = []
    for f in frases:
        p = re.split(r"(Pedro Rosemblat|Javier Milei): ", f["text"])
        if p[0].strip(): out.append((f["speaker"].split()[-1], p[0].strip(), f["ini"], f["fin"]))
        out += [(p[i].split()[-1], p[i + 1].strip(), f["ini"], f["fin"]) for i in range(1, len(p) - 1, 2) if p[i + 1].strip()]
    return out

@paso
def comparar_voces(trozos, ref):
    """Control independiente: en ventanas donde Chequeado marca una sola persona, coincide mi asignacion?"""
    v = {}
    for q, _, a, b in ref: v.setdefault((a, b), set()).add(q)
    bien = tot = 0
    for (a, b), q in v.items():
        if len(q) != 1: continue
        for r in trozos[(trozos.ini >= a) & (trozos.fin <= b) & ~trozos.voz_dudosa].itertuples(): tot += r.n; bien += r.n * (r.quien in q)
    print(f"  coincidencia con Chequeado: {bien/max(tot,1):.1%} de {tot} palabras"); return bien / max(tot, 1)

def leer_cuadros(video, fps=2, ancho=1280, alto=720, inicio=0, dur=None):
    """Genera (segundo, cuadro BGR) sin cargar el video en memoria."""
    c = ["ffmpeg", "-v", "error", "-ss", str(inicio), "-i", video]
    if dur: c += ["-t", str(dur)]
    vf = f"fps={fps},scale={ancho}:{alto}:force_original_aspect_ratio=decrease,pad={ancho}:{alto}:(ow-iw)/2:(oh-ih)/2"
    p = subprocess.Popen(c + ["-an", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = ancho * alto * 3; i = 0
    while len(b := p.stdout.read(n)) == n:
        yield inicio + i / fps, np.frombuffer(b, np.uint8).reshape(alto, ancho, 3); i += 1
    if p.wait() != 0: raise RuntimeError("ffmpeg no pudo leer el video")

@paso
def armar_trozos(palabras, pausa=0.35, maximo=6.0):
    """palabras: [{ini, fin, txt}] -> trozos cortos, cada uno de una sola voz probable."""
    out, act = [], []
    for w in palabras:
        if act and (w["ini"] - act[-1]["fin"] > pausa or w["fin"] - act[0]["ini"] > maximo
                    or act[-1]["txt"].strip()[-1:] in ".?!"):
            out.append(act); act = []
        act.append(w)
    if act: out.append(act)
    return pd.DataFrame([dict(ini=t[0]["ini"], fin=t[-1]["fin"], n=len(t),
                              txt="".join(x["txt"] for x in t).strip()) for t in out])

@paso
def unir_turnos(trozos, hueco=2.0):
    """Une trozos seguidos de la misma persona."""
    out = []
    for r in trozos.sort_values("ini").to_dict("records"):
        if out and out[-1]["quien"] == r["quien"] and r["ini"] - out[-1]["fin"] <= hueco:
            out[-1]["fin"] = r["fin"]; out[-1]["txt"] += " " + r["txt"]
        else: out.append({k: r[k] for k in ("ini", "fin", "quien", "txt")})
    return pd.DataFrame(out)

def z_propio(s):
    """Desvio respecto de lo habitual en la MISMA persona (mediana y MAD), acotado."""
    s = pd.Series(s, dtype=float); med = s.median(); mad = (s - med).abs().median() * 1.4826
    if not np.isfinite(mad) or mad < 1e-9: mad = s.std()
    if not np.isfinite(mad) or mad < 1e-9: return s * 0.0
    return ((s - med) / mad).clip(-4, 4)

PESOS = {"cara_neg": .25, "volumen": .15, "tono": .10, "voz_activacion": .25, "voz_neg": .10, "texto_neg": .15}

@paso
def serie_tension(caras, trozos, personas, t0, t1, suav=7):
    """Una fila por segundo y persona. 'tension' es el nombre histórico del índice relativo (0 a 100)."""
    out = []; idx = np.arange(int(t0), int(np.ceil(t1)))
    for p in personas:
        d = pd.DataFrame(index=idx); c = caras[caras.quien == p]
        d["cara_neg"] = c.groupby(c.t.astype(int)).cara_neg.mean().reindex(idx)
        V = [k for k in PESOS if k != "cara_neg"]
        for k in V: d[k] = np.nan
        for r in trozos[trozos.quien == p].itertuples():
            m = (idx >= int(r.ini)) & (idx <= int(r.fin))
            for k in V: d.loc[m, k] = getattr(r, k, np.nan)
        z = pd.DataFrame({k: z_propio(d[k]) for k in PESOS}); w = pd.Series(PESOS)
        cob = z.notna().mul(w).sum(axis=1)
        cru = (z.mul(w).sum(axis=1) / cob.where(cob > 0)).rolling(suav, center=True, min_periods=1).mean()
        # escala absoluta en desvios propios: 50 = habitual, ~88 = 2 desvios. (Un percentil inflaba el ruido.)
        d["tension"] = 50 + 50 * np.tanh((cru - cru.median()) / 2); d["cobertura"] = cob.round(2)
        d["quien"] = p; d["t"] = idx
        # acumulado: solo lo que pasa por encima de lo habitual, en puntos-minuto
        d["acumulado"] = ((d.tension - 60).clip(lower=0).fillna(0) / 60).cumsum()
        out.append(d)
    return pd.concat(out, ignore_index=True)

@paso
def picos(serie, n=8, separacion=45):
    out = []
    for p, d in serie[(serie.cobertura > 0) & serie.tension.notna()].groupby("quien"):   # solo donde esa persona habla
        el = []
        for r in d.sort_values(["tension", "cobertura"], ascending=False).itertuples():
            if all(abs(r.t - x) >= separacion for x in el):
                el.append(r.t); out.append(dict(quien=p, t=int(r.t), tension=round(r.tension, 1), cobertura=r.cobertura))
            if len(el) == n: break
    return pd.DataFrame(out)

@paso
def medir_preguntas(turnos, serie, previo=60, minimo=4, ventana=90, habla_min=8):
    """Cada pregunta y la tension del otro al responder: desde ahi hasta la pregunta siguiente (maximo `ventana` s)."""
    T = turnos.sort_values("ini").to_dict("records"); C = ["t","pregunta","pregunto","respondio","respuesta","antes","durante","cambio","habla"]
    Q = [i for i, q in enumerate(T[:-1]) if "?" in q["txt"] and len(q["txt"].split()) >= minimo]; out = []
    for i in Q:
        q = T[i]; sig = next((T[k]["ini"] for k in Q if k > i and T[k]["quien"] == q["quien"]), 1e9); fin = min(sig, q["fin"] + ventana)
        R = [r for r in T[i + 1:] if r["quien"] != q["quien"] and r["ini"] < fin]
        if not R: continue
        s = serie[(serie.quien == R[0]["quien"]) & (serie.cobertura > 0)].set_index("t").tension
        d, a = s[(s.index >= int(q["fin"])) & (s.index < fin)], s[(s.index >= q["ini"] - previo) & (s.index < int(q["ini"]))]
        if len(d) < habla_min: continue
        out.append(dict(t=q["ini"], pregunta=q["txt"], pregunto=q["quien"], respondio=R[0]["quien"], respuesta=" ".join(r["txt"] for r in R)[:900],
                        antes=round(a.mean(), 1) if len(a) >= 5 else None, durante=round(d.mean(), 1), cambio=round(d.mean() - a.mean(), 1) if len(a) >= 5 else None, habla=len(d)))
    return pd.DataFrame(out, columns=C).sort_values("durante", ascending=False).reset_index(drop=True)

@paso
def a_reloj_video(trozos, reloj, desfase):
    """Pasa los tiempos del audio de Chequeado (sin las partes que no publico) al reloj del video."""
    A, H = np.array(reloj["audio"]), np.array(reloj["hora"], dtype=float); t = trozos.copy()
    # la hora de cada fragmento viene con unos segundos de ruido; el atraso real solo cambia donde falta audio
    H = A + pd.Series(H - A).rolling(7, center=True, min_periods=1).median().to_numpy() if len(A) > 7 else H
    k = np.clip(np.searchsorted(A, trozos["ini"], side="right") - 1, 0, len(A) - 1); corr = H[k] - A[k] + desfase
    for c in ("ini", "fin"): t[c] = trozos[c] + corr   # la misma correccion para los dos: la frase conserva su duracion
    if not np.allclose(t.fin - t.ini, trozos.fin - trozos.ini): raise ValueError("el cambio de reloj altero la duracion de las frases")
    return t

@paso
def asignar_voces(trozos, entrevistador="Rosemblat", entrevistado="Milei"):
    """El entrevistador es la voz con mas preguntas cada 100 palabras."""
    g = trozos[~trozos.voz_dudosa].groupby("voz").apply(lambda d: 100 * d.txt.str.count(r"\?").sum() / max(d.n.sum(), 1), include_groups=False)
    if len(g) < 2: raise ValueError("solo se encontro una voz")
    e = int(g.idxmax()); print(f"  preguntas cada 100 palabras: {g.round(2).to_dict()}")
    if g.max() < 1.5 * g.min(): print("  [ATENCION] diferencia chica: revisar nombres con el texto")
    return {e: entrevistador, 1 - e: entrevistado}

@paso
def asignar_caras(caras, trozos):
    """La cara cuya boca se mueve mas (o esta mas en camara) cuando habla una voz, es de esa voz."""
    seg = pd.Series(index=np.arange(int(trozos.ini.min()), int(trozos.fin.max()) + 1), dtype=object)
    for r in trozos[~trozos.voz_dudosa].itertuples(): seg.loc[int(np.ceil(r.ini)):int(r.fin)] = r.quien
    c = caras[~caras.cara_dudosa].assign(habla=lambda d: d.t.astype(int).map(seg)).dropna(subset=["habla"])
    P = sorted(trozos.quien.unique()); total = seg.value_counts()
    def puntos(k, p):
        a, b = c[(c.cara == k) & (c.habla == p)], c[(c.cara == k) & (c.habla != p)]
        mov = (a.mov.mean() - b.mov.mean()) / (c.mov.std() + 1e-9)
        pres = a.t.nunique() / total[p] - b.t.nunique() / max(total.sum() - total[p], 1)
        return np.nan_to_num(mov) + np.nan_to_num(pres)
    r = puntos(0, P[0]) + puntos(1, P[1]) - puntos(0, P[1]) - puntos(1, P[0])
    print(f"  evidencia cara-voz: {r:.2f} (signo = asignacion, cerca de 0 = dudosa)")
    if abs(r) < .2: print("  [ATENCION] asignacion de caras dudosa")
    return {0: P[0], 1: P[1]} if r >= 0 else {0: P[1], 1: P[0]}

@paso
def voces_por_ejemplo(E, trozos, ref, margen=.05):
    """Aprende cada voz de tramos donde Chequeado marca un solo hablante; mide el acierto en tramos no usados."""
    v = {}
    for q, _, a, b in ref: v.setdefault((a, b), set()).add(q)
    solo = [(a, b, next(iter(q))) for (a, b), q in sorted(v.items()) if len(q) == 1]
    et, lado = np.full(len(trozos), None, object), np.zeros(len(trozos), int); I, F = trozos.ini.values, trozos.fin.values
    cuenta = {}   # alterna por persona, para que las dos mitades tengan ejemplos de ambos
    for a, b, q in solo: m = (I >= a - .2) & (F <= b + .2); et[m] = q; lado[m] = cuenta.get(q, 0) % 2; cuenta[q] = cuenta.get(q, 0) + 1
    N = sorted({q for *_, q in solo}); E = E / np.linalg.norm(E, axis=1, keepdims=True)
    def notas(usar):
        C = []
        for q in N:
            m = usar & (et == q); c = np.median(E[m], axis=0)
            for _ in range(3):   # limpia ejemplos mal etiquetados
                p = E[m] @ (c / np.linalg.norm(c)); c = E[m][p >= np.quantile(p, .3)].mean(0)
            C.append(c / np.linalg.norm(c))
        return E @ np.array(C).T
    ac = {q: [] for q in N}; largo = (F - I) >= 1
    for k in (0, 1):
        s = notas((et != None) & (lado != k)); pr = np.array(N, object)[s.argmax(1)]
        for q in N: ac[q].append((pr[(et == q) & (lado == k) & largo] == q).mean())
    ac = {q: round(float(np.mean(x)), 3) for q, x in ac.items()}
    s = notas(et != None); o = np.sort(s, axis=1); t = trozos.copy()
    t["quien"] = np.array(N, object)[s.argmax(1)]; t["voz_dudosa"] = (o[:, -1] - o[:, -2]) < margen
    print(f"  acierto en tramos no vistos: {ac} | dudosos: {t.voz_dudosa.mean():.0%} | trozos: {t.quien.value_counts().to_dict()}"); return t, ac

@paso
def exportar(ruta, **tablas):
    j = {k: json.loads(v.round(3).to_json(orient="records", force_ascii=False)) for k, v in tablas.items()}
    j["aviso"] = "Índice exploratorio de voz y texto. La referencia es individual y se limita a esta entrevista. No permite inferir emociones ni veracidad."
    with open(ruta, "w", encoding="utf-8") as f: json.dump(j, f, ensure_ascii=False)
    return ruta
