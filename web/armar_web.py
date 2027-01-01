"""Arma docs/index.html con la plantilla y los datos. Uso: python armar_web.py"""
import pathlib, re, sys
AQUI = pathlib.Path(__file__).parent; A = AQUI.parent / "analisis"; VER = "1.3.0"
sys.path.insert(0, str(A)); from nucleo import paso
@paso
def armar():
    le = lambda p: p.read_text(encoding="utf-8").replace("<", "\\u003c"); s = (AQUI / "plantilla.html").read_text(encoding="utf-8")
    for k, p in dict(DATOS=A/"datos.json", HUD=A/"hud.json", ALIVIO=A/"alivio.json", VOLUMEN=A/"volumen.json", SONRISAS=A/"sonrisas.json", MALLA=AQUI/"malla.json", CHEQUEO=A/"chequeo.json").items(): s = s.replace(f"__{k}__", le(p))
    s = s.replace("__VER__", VER); falta = re.search(r"__[A-Z]+__", s)
    if falta: raise ValueError(f"[ROTO] quedo sin reemplazar {falta.group()}")
    return s
if __name__ == "__main__":
    (AQUI.parent / "docs" / "index.html").write_bytes(armar().encode()); print("[OK] docs/index.html")
