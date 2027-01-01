"""Volumen real de la entrevista, 10 veces por segundo, para el grafico de la voz. Usa salida/a.raw, que deja completo.py.
Un caracter por decima de segundo: 64 niveles, del percentil 5 al 99,5 en decibeles."""
import json, pathlib
import numpy as np
from nucleo import paso
A = pathlib.Path(__file__).resolve().parent; L = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
def niveles(x, n=800):
    """Muestras a 8000 por segundo -> un caracter por decima de segundo."""
    x = x[:len(x) // n * n].reshape(-1, n)
    d = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1); a, b = np.percentile(d, [5, 99.5]); v = np.clip((d - a) / (b - a) * 63, 0, 63).round().astype(int)
    return "".join(L[k] for k in v)
@paso
def generar_volumen(entrada=A.parent / "salida" / "a.raw", salida=A / "volumen.json"):
    v = niveles(np.fromfile(entrada, "<i2").astype("f4")); json.dump(v, open(salida, "w")); print("[OK] volumen.json", len(v), "decimas")
if __name__ == "__main__": generar_volumen()
