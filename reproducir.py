"""Recalcula todo y lo compara con lo publicado.

  python reproducir.py                      desde analisis/medidas.json (sin GPU, menos de un minuto)
  python reproducir.py mi/resultado.json    desde el resultado.json que genera el notebook en Colab
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
R = pathlib.Path(__file__).parent.resolve(); A = R / "analisis"; propio = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
def correr(carpeta, *guiones):
    for g in guiones:
        print(f"[INICIO] {g}", flush=True); p = subprocess.run([sys.executable, g], cwd=carpeta, env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}, capture_output=True, text=True, encoding="utf-8")
        if p.returncode: print(p.stdout[-800:], p.stderr[-2500:]); sys.exit(f"[ROTO] {g}")
        print(f"[OK]     {g}")
lee = lambda p: json.loads(p.read_text(encoding="utf-8"))
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d) / "analisis"; shutil.copytree(A, d, ignore=shutil.ignore_patterns("resultado.json", "datos.json", "hud.json", "alivio.json", "sonrisas.json", "preguntas.json", "__pycache__"))
    if propio: shutil.copy(propio, d / "resultado.json")
    correr(d, "datos_pagina.py", "datos_hud.py"); correr(d, "datos_alivio.py", "datos_gestos.py")
    n, v, hn, hv = lee(d / "datos.json"), lee(A / "datos.json"), lee(d / "hud.json"), lee(A / "hud.json"); sonr = lee(d / "sonrisas.json") == lee(A / "sonrisas.json")
clave = lambda D: [(p["q"], p["t"], p["v"], p["cap"]) for p in D["picos"]]
if propio:   # el audio se vuelve a transcribir: puede variar apenas
    dif = [abs(n["medias"][c][q] - v["medias"][c][q]) for c in v["medias"] for q in v["medias"][c] if n["medias"][c][q] is not None and v["medias"][c][q] is not None]
    print(f"\nDiferencia en el promedio por tema: {sum(dif)/len(dif):.2f} puntos en promedio, {max(dif):.2f} la mayor (escala de 0 a 100)")
    cerca = sum(any(a[0] == b[0] and abs(a[1] - b[1]) < 20 for b in clave(n)) for a in clave(v)); print(f"Picos que coinciden: {cerca} de {len(v['picos'])}")
    for q in ("Milei", "Rosemblat"): print(q, "| tema mas tenso, nuevo y publicado:", *[max((m[q], c) for c, m in D["medias"].items() if m[q] is not None)[1] for D in (n, v)], sep="  ")
    sys.exit(0 if max(dif) < 3 else "[ATENCION] hay diferencias grandes: revisar versiones")
P = {"sonrisas": sonr, "tension cada 5 segundos": n["serie"] == v["serie"], "promedio por tema": n["medias"] == v["medias"], "picos": clave(n) == clave(v), "datos por segundo y por minuto": hn == hv}
sys.path.insert(0, str(R / "web")); from armar_web import armar
P["pagina web"] = armar().encode() == (R / "docs" / "index.html").read_bytes()
print(); [print("[OK]  " if ok else "[ROTO]", k) for k, ok in P.items()]
sys.exit(0 if all(P.values()) else "\n[ROTO] no coincide con lo publicado") if not all(P.values()) else print("\nMismo resultado que el publicado.")
