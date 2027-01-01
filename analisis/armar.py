from nucleo import paso
r=lambda f: open(f,encoding="utf-8").read()
M,C=(lambda t:("markdown",t)),(lambda t:("code",t))
def celdas():
    """El contenido del notebook, en orden: [(tipo, texto)]."""
    return [M("# Emoción entrevista: Milei–Rosemblat\nTranscribe, separa las voces y mide la tensión segundo a segundo. Mide señales observables contra lo habitual de cada persona; **no detecta mentiras ni emociones internas**.\n\n**Para reproducirlo:** Entorno de ejecución → Cambiar tipo → GPU T4, y después Ejecutar todo. Al final se descarga `resultado.json`. En tu computadora: `python reproducir.py resultado.json` lo compara con lo publicado."),
C('import subprocess, os\nprint(subprocess.run("nvidia-smi -L", shell=True, capture_output=True, text=True).stdout or "SIN GPU")'),
C("# Versiones con las que se hizo el analisis\n!pip install -q openai-whisper==20250625 speechbrain==1.1.2 praat-parselmouth==0.4.7 soundfile==0.14.0 pytest 2>&1 | tail -3\n!pip freeze | grep -iE '^(torch|torchaudio|transformers|openai-whisper|speechbrain|praat|numpy|pandas)=='"),
C("%%writefile nucleo.py\n"+r("nucleo.py")),C("%%writefile modelos.py\n"+r("modelos.py")),C("%%writefile test_nucleo.py\n"+r("test_nucleo.py")),
C("!python -m pytest -q test_nucleo.py 2>&1 | tail -5"),
C(r('celda_audio.py')),C(r('celda_analisis.py')),C(r('celda_salida.py'))]
@paso
def armar_notebook(destino="../emocion_entrevista.ipynb"):
    import nbformat as nb
    from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell
    c=[new_markdown_cell(t) if k=="markdown" else new_code_cell(t) for k,t in celdas()]
    n=new_notebook(cells=c,metadata={"accelerator":"GPU","colab":{"provenance":[],"gpuType":"T4"},"kernelspec":{"name":"python3","display_name":"Python 3"}})
    nb.validate(n); nb.write(n,destino); print("notebook ok",len(c))
if __name__ == "__main__": armar_notebook()
