"""Actualiza las celdas del notebook a partir del código versionado."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
RUTA = BASE.parent / "emocion_entrevista.ipynb"
INTRO = """# Voz y texto en una entrevista
Pedro Rosemblat entrevista a Javier Milei · Gelatina · 23 de diciembre de 2026.

Este cuaderno transcribe el audio, asigna voces y combina cinco señales por persona. **El índice no determina emociones, veracidad ni intención.** Las marcas de tiempo del archivo intermedio corresponden al audio de referencia. Para alinearlas con el video, seguí los pasos de METODOLOGIA.md.

Usá un entorno nuevo de Google Colab con GPU. La ejecución descarga modelos y audio de fuentes externas. El archivo resultado.json contiene transcripciones y debe quedar fuera del repositorio."""


def generar():
    def fuente(nombre):
        return (BASE / f"{nombre}.py").read_text(encoding="utf-8")

    celdas = [
        ("31df2cb3", INTRO),
        ("fb99731b", "import subprocess, os\nprint(subprocess.run(\"nvidia-smi -L\", shell=True, capture_output=True, text=True).stdout or \"SIN GPU\")"),
        ("aafcc7b4", "%pip install -q openai-whisper speechbrain praat-parselmouth soundfile transformers safetensors pytest"),
        ("5b4d6a30", "%%writefile nucleo.py\n" + fuente("nucleo")),
        ("00dfd00c", "%%writefile modelos.py\n" + fuente("modelos")),
        ("61093d87", "%%writefile test_nucleo.py\n" + fuente("test_nucleo")),
        ("80e80e80", "subprocess.run(['python', '-m', 'pytest', '-q', 'test_nucleo.py'], check=True)"),
        ("f5cc6fe2", fuente("celda_audio")),
        ("e48625ca", fuente("celda_analisis")),
        ("ab3f9f0e", fuente("celda_salida")),
    ]
    cells = []
    for i, (ident, texto) in enumerate(celdas):
        cell = {"cell_type": "code" if i else "markdown", "id": ident, "metadata": {},
                "source": texto.splitlines(keepends=True)}
        if i:
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)
    return {
        "cells": cells,
        "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []},
                     "kernelspec": {"display_name": "Python 3", "name": "python3"}},
        "nbformat": 4, "nbformat_minor": 5,
    }


if __name__ == "__main__":
    contenido = json.dumps(generar(), indent=1, ensure_ascii=False, sort_keys=True)
    RUTA.write_text(contenido + "\n", encoding="utf-8", newline="\n")
    print(RUTA)
