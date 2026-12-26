import nbformat as nb
from nbformat.v4 import new_notebook as N, new_code_cell as C, new_markdown_cell as M
r=lambda f: open(f).read()
c=[M("# Emoción entrevista: Milei–Rosemblat\nTranscribe, separa las voces y mide la tensión segundo a segundo. Mide señales observables contra lo habitual de cada persona; **no detecta mentiras ni emociones internas**.\n\n**Para reproducirlo:** Entorno de ejecución → Cambiar tipo → GPU T4, y después Ejecutar todo. Al final se descarga `resultado.json`. En tu computadora: `python reproducir.py resultado.json` lo compara con lo publicado."),
C('import subprocess, os\nprint(subprocess.run("nvidia-smi -L", shell=True, capture_output=True, text=True).stdout or "SIN GPU")'),
C("# Versiones con las que se hizo el analisis\n!pip install -q openai-whisper==20250625 speechbrain==1.1.2 praat-parselmouth==0.4.7 soundfile==0.14.0 pytest 2>&1 | tail -3\n!pip freeze | grep -iE '^(torch|torchaudio|transformers|openai-whisper|speechbrain|praat|numpy|pandas)=='"),
C("%%writefile nucleo.py\n"+r("nucleo.py")),C("%%writefile modelos.py\n"+r("modelos.py")),C("%%writefile test_nucleo.py\n"+r("test_nucleo.py")),
C("!python -m pytest -q test_nucleo.py 2>&1 | tail -5"),
C(r('celda_audio.py')),C(r('celda_analisis.py')),C(r('celda_salida.py'))]
n=N(cells=c,metadata={"accelerator":"GPU","colab":{"provenance":[],"gpuType":"T4"},"kernelspec":{"name":"python3","display_name":"Python 3"}})
nb.validate(n); nb.write(n,"../emocion_entrevista.ipynb"); print("notebook ok",len(c))
