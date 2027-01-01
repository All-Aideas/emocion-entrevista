# Audio y texto publicados por Chequeado (transcripción pública de la entrevista)
import json, time, urllib.request, subprocess
import numpy as np, pandas as pd, soundfile as sf
from nucleo import *; from modelos import *
API = "https://beta-transcript.chequeabot.com/api/public/v1/transcripts/20261223-153634-cf8d/"
def bajar(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "analisis-entrevista/1.0"}), timeout=30).read()
        except Exception as e:
            if k == 3 or getattr(e, "code", 0) in (401, 403, 429): raise
            time.sleep(2 ** k)
@paso
def traer_audio():
    S = json.loads(bajar(API))["sentences"]; fr, meta = [], []
    for i, s in enumerate(S):
        a, b = tramo(s["audio"]); f = f"/content/a/{i}.mp3"
        if not os.path.exists(f): os.makedirs("/content/a", exist_ok=True); open(f, "wb").write(bajar(s["audio"])); time.sleep(.1)
        p = subprocess.run([programa("ffmpeg"), "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True)
        fr.append((a, b, np.frombuffer(p.stdout, "float32"))); meta.append(dict(ini=a, fin=b, text=s["text"], speaker=s["speaker"], hora=s["created_on"]))
        if i % 100 == 0: print(f"  fragmento {i}/{len(S)}", flush=True)
    return fr, meta
fr, meta = traer_audio(); x, cob = armar_linea(fr); assert cob > .90, f"QA: faltan partes del audio ({cob:.1%})"
T0 = meta[0]["ini"]; print("primer fragmento en", T0, "s | último termina en", meta[-1]["fin"], "s"); ref = partes(meta)
huecos = sorted([(round(q["ini"] - p["fin"], 1), round(p["fin"])) for p, q in zip(meta, meta[1:]) if q["ini"] - p["fin"] > 1], reverse=True); print("huecos > 1 s:", len(huecos), "| suma", round(sum(h[0] for h in huecos)), "s | mayores", huecos[:6])
seg = pd.to_datetime([m["hora"] for m in meta]); ref_yt = (seg - seg[0]).total_seconds().values
