# @funcion  Extraer audio
# @criterio Del video sale un audio mono a 16000 por segundo con el tramo pedido; si el video no existe, avisa
# @riesgo   medio
# @archivos analisis/nucleo.py
import subprocess, pytest, nucleo
from test_nucleo import video, test_audio

def test_video_que_no_existe(tmp_path):
    with pytest.raises(subprocess.CalledProcessError): nucleo.extraer_audio(str(tmp_path / "nada.mp4"), str(tmp_path / "a.wav"))
