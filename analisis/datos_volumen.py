"""Volumen real de la entrevista, 10 veces por segundo, para el grafico de la voz. Usa salida/a.raw, que deja completo.py.
Un caracter por decima de segundo: 64 niveles, del percentil 5 al 99,5 en decibeles."""
import json, pathlib
import numpy as np
A = pathlib.Path(__file__).resolve().parent; L = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
x = np.fromfile(A.parent / "salida" / "a.raw", "<i2").astype("f4"); n = 800; x = x[:len(x) // n * n].reshape(-1, n)
d = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1); a, b = np.percentile(d, [5, 99.5]); v = np.clip((d - a) / (b - a) * 63, 0, 63).round().astype(int)
json.dump("".join(L[k] for k in v), open(A / "volumen.json", "w")); print("[OK] volumen.json", len(v), "decimas")
