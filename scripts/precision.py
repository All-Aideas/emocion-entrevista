"""Compara un informe del modo prensa con lo que se dijo de verdad, escrito a mano.

python scripts/precision.py prensa.json referencia.txt
WER = (cambiadas + omitidas + agregadas) / palabras de la referencia. Menos es mejor.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prensa.flags import paso
from prensa.idioma import PERFILES, normal

NEGACIONES = {t for p in PERFILES.values() for t in p[4].split()}


def palabras(texto):
    return re.findall(r"\w+(?:'\w+)*", normal(texto))


def es_negacion(t):
    return t in NEGACIONES or (t or "").endswith("n't")


@paso
def comparar(referencia, obtenido):
    """Alineación de Levenshtein por palabras."""
    a, b = palabras(referencia), palabras(obtenido)
    if not a:
        raise ValueError("Referencia vacía")
    tabla = [list(range(len(b)+1))]
    for i, x in enumerate(a, 1):
        previa, fila = tabla[-1], [i]
        for j, y in enumerate(b, 1):
            fila.append(min(previa[j-1]+(x != y), previa[j]+1, fila[-1]+1))
        tabla.append(fila)
    i, j, pares = len(a), len(b), []
    while i or j:
        if i and j and tabla[i][j] == tabla[i-1][j-1]+(a[i-1] != b[j-1]):
            i, j = i-1, j-1
            pares.append((a[i], b[j]))
        elif i and tabla[i][j] == tabla[i-1][j]+1:
            i -= 1
            pares.append((a[i], None))
        else:
            j -= 1
            pares.append((None, b[j]))
    errores = [p for p in pares if p[0] != p[1]]
    return dict(wer=round(100*len(errores)/len(a), 1), palabras=len(a),
                cambiadas=sum(None not in p for p in errores), omitidas=sum(p[1] is None for p in errores),
                agregadas=sum(p[0] is None for p in errores),
                # Perder un «no» da vuelta una cita. Se cuenta aparte.
                negaciones=sum(es_negacion(x) != es_negacion(y) for x, y in errores),
                cambios=[c for c, _ in Counter(p for p in errores if None not in p).most_common(15)])


@paso
def medir_archivos(informe, referencia):
    d = json.loads(Path(informe).read_text(encoding="utf8"))
    texto = " ".join(f["texto"] for f in sorted(d["frases"], key=lambda f: f["inicio"]))
    return dict(comparar(Path(referencia).read_text(encoding="utf-8-sig"), texto), faltantes=len(d["faltantes"]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("informe", type=Path)
    cli.add_argument("referencia", type=Path)
    p = cli.parse_args()
    print(json.dumps(medir_archivos(p.informe, p.referencia), indent=2, ensure_ascii=False))
