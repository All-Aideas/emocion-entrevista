import nbformat as nb
from nbformat.v4 import new_notebook as N, new_code_cell as C, new_markdown_cell as M
r=lambda f: open(f).read()
c=[M("# Emoción entrevista: Milei–Rosemblat\nTranscribe, separa las voces y mide la tensión segundo a segundo. Mide señales observables contra lo habitual de cada persona; **no detecta mentiras ni emociones internas**."),
C('import subprocess, os\nprint(subprocess.run("nvidia-smi -L", shell=True, capture_output=True, text=True).stdout or "SIN GPU")'),
C("!pip install -q openai-whisper speechbrain hsemotion-onnx praat-parselmouth soundfile pytest 2>&1 | tail -3"),
C("%%writefile nucleo.py\n"+r("nucleo.py")),C("%%writefile modelos.py\n"+r("modelos.py")),C("%%writefile test_nucleo.py\n"+r("test_nucleo.py")),
C("!python -m pytest -q test_nucleo.py 2>&1 | tail -5"),
C(r('celda_audio.py')),C(r('celda_analisis.py')),C(r('celda_salida.py'))]
n=N(cells=c,metadata={"accelerator":"GPU","colab":{"provenance":[],"gpuType":"T4"},"kernelspec":{"name":"python3","display_name":"Python 3"}})
nb.validate(n); nb.write(n,"../emocion_entrevista.ipynb"); print("notebook ok",len(c))
