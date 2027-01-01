import importlib, nucleo, modelos; importlib.reload(nucleo); importlib.reload(modelos); from nucleo import *; from modelos import *
W = "/content/audio.wav"
@paso
def correr(a, b):
    sf.write(W, x[int(a * 16000):int(b * 16000)], 16000); pal = transcribir(W); assert len(pal) > 50, "QA: casi no hay texto"
    t = carga_texto(tono_emocional(W, rasgos_voz(W, armar_trozos(pal))))
    assert t.texto_neg.between(0, 1).all() and t.volumen.notna().mean() > .95, "QA: faltan rasgos"
    t[["ini", "fin"]] += a; return t
if "trozos" not in globals():
    print("=== PRUEBA DE 3 MINUTOS ==="); correr(1800, 1980); print("=== COMPLETO ==="); trozos = correr(T0, meta[-1]["fin"])
sf.write(W, x, 16000); trozos, acierto = voces_por_ejemplo(huellas_voz(W, trozos), trozos, ref)
assert min(acierto.values()) > .85, "QA: no distingue bien las voces"
print(trozos.groupby("quien")[["volumen", "tono", "ritmo", "voz_activacion", "voz_neg", "texto_neg"]].median().round(2).to_string())
