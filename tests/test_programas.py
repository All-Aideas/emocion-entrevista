# @funcion  Encontrar ffmpeg
# @criterio Lo encuentra en el PATH o en la carpeta bin del usuario; si no está, dice qué falta y dónde ponerlo
# @riesgo   alto
# @archivos analisis/nucleo.py
import os, pathlib, pytest, nucleo

def poner(carpeta):
    carpeta.mkdir(); f = carpeta / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg"); f.write_bytes(b""); f.chmod(0o755); return f

@pytest.fixture
def casa(tmp_path, monkeypatch):
    """Un usuario inventado, sin nada en el PATH."""
    (tmp_path / "vacia").mkdir(); monkeypatch.setenv("PATH", str(tmp_path / "vacia")); monkeypatch.chdir(tmp_path / "vacia"); monkeypatch.setattr(pathlib.Path, "home", lambda: tmp_path); return tmp_path

def test_en_la_carpeta_del_usuario(casa):
    f = poner(casa / "bin"); assert os.path.samefile(nucleo.programa("ffmpeg"), f)

def test_primero_el_del_path(casa, monkeypatch):
    poner(casa / "bin"); f = poner(casa / "otra"); monkeypatch.setenv("PATH", str(casa / "otra")); assert os.path.samefile(nucleo.programa("ffmpeg"), f)

def test_si_falta_lo_dice(casa):
    with pytest.raises(FileNotFoundError, match="Falta ffprobe.*bin"): nucleo.programa("ffprobe")
