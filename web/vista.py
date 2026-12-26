"""Vista estática de los minutos del panel, sin interpolar huecos."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
RUTA = BASE / "recorrido.svg"


def generar():
    minutos = json.loads((BASE.parent / "analisis/hud.json").read_text(encoding="utf-8"))["min"]
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1056" height="350" viewBox="0 0 1056 350" role="img" aria-labelledby="titulo desc">',
        '<title id="titulo">Índice medio de voz y texto por minuto</title>',
        '<desc id="desc">Dos series con referencia individual en 50. Se omiten minutos con menos de tres segundos asignados a esa voz.</desc>',
        '<rect width="1056" height="350" rx="12" fill="#101e2d"/>',
        '<g font-family="Segoe UI, Arial, sans-serif" fill="#c2d1e1" font-size="15">',
        '<text x="28" y="38" font-size="22" font-weight="600" fill="#f2f7fc">Índice medio por minuto</text>',
        '<text x="1026" y="37" text-anchor="end">50 = referencia individual</text>',
    ]
    for clave, nombre, color, centro in [("M", "Javier Milei", "#68dece", 115),
                                         ("R", "Pedro Rosemblat", "#d3def6", 231)]:
        partes.append(f'<text x="28" y="{centro+5}" font-size="16" font-weight="600" fill="{color}">{nombre}</text>')
        for valor in (100, 50, 0):
            y = centro + 50 - valor
            trazo = "#658297" if valor == 50 else "#2b4053"
            partes.append(f'<path d="M180 {y}H1026" stroke="{trazo}"/>')
            partes.append(f'<text x="172" y="{y+5}" text-anchor="end" font-size="13">{valor}</text>')
        barras = []
        for i, minuto in enumerate(minutos):
            if minuto[clave] is not None:
                barras.append(f"M{183+6*i} {centro}V{centro+50-minuto[clave][0]}")
        partes.append(f'<path d="{"".join(barras)}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
    for minuto in range(0, 141, 20):
        partes.append(f'<text x="{183+6*minuto}" y="306" text-anchor="middle">{minuto//60}:{minuto%60:02}</text>')
    partes += [
        '<text x="28" y="306">Hora y minuto</text>',
        '<text x="28" y="334" font-size="14">Cada barra representa un minuto con al menos tres segundos de voz asignada. Los huecos indican cobertura insuficiente.</text>',
        '</g></svg>',
    ]
    return "\n".join(partes) + "\n"


if __name__ == "__main__":
    RUTA.write_text(generar(), encoding="utf-8", newline="\n")
