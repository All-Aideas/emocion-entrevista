# @funcion Diagnóstico e instalación para prensa
# @criterio Diagnóstico sin red, indica módulos y recursos faltantes, comprueba versiones y no publica datos de usuario
# @riesgo alto
# @archivos iniciar.py, prensa/equipo.py, requirements-prensa.txt
import json
from prensa import equipo
from conftest import RAIZ

def test_maquina():
    d=equipo.diagnostico()
    assert d["python"] and d["cpu"] and d["disco_gb"]>=0
    assert "numpy" in d["versiones"] and "voz" in d
    assert str(RAIZ) not in json.dumps(d)
    assert (RAIZ/"iniciar.py").exists() and (RAIZ/"requirements-prensa.txt").exists()

def test_faltantes(monkeypatch):
    monkeypatch.setattr(equipo,"version",lambda k:None)
    monkeypatch.setattr(equipo,"ram",lambda:(2,1))
    d=equipo.diagnostico()
    assert "numpy" in d["faltan"] and not d["listo"] and d["avisos"]
    assert d["voz"] is None

def test_perfiles_de_modelo(tmp_path,monkeypatch):
    monkeypatch.setattr(equipo,"CACHE",tmp_path)
    monkeypatch.setattr(equipo,"DIR_EDAD",tmp_path/"edad")
    assert equipo.local("voz") is None
    p=tmp_path/"models--Systran--faster-whisper-small"/"snapshots"/"abc"
    p.mkdir(parents=True)
    (p/"model.bin").touch()
    assert equipo.local("voz") is None
    for name in ("config.json","model.bin","tokenizer.json","vocabulary.txt"):
        (p/name).write_bytes(b"ok")
    assert equipo.local("voz")==p
    assert equipo.local("edad") is None

def test_lanzador_y_asistentes():
    assert (RAIZ/"AGENTS.md").read_bytes()==(RAIZ/"CLAUDE.md").read_bytes()
    for f in ("AGENTS.md","prensa.bat"):
        texto=(RAIZ/f).read_text(encoding="utf-8")
        assert "iniciar.py --check" in texto and ".venv" in texto and "iniciar.py" in texto
    assert "python -m pip install -r requirements-prensa.txt" in (RAIZ/"AGENTS.md").read_text(encoding="utf-8")

def test_version_incompatible(monkeypatch):
    monkeypatch.setattr(equipo,"version",lambda k:"0.0.1" if k=="numpy" else None)
    assert "numpy" in equipo.diagnostico()["incompatibles"]

def test_hilos_segun_procesador(monkeypatch):
    for cpu,hilos in ((2,4),(8,4),(12,6),(16,8),(64,8),(None,4)):
        monkeypatch.setattr(equipo.os,"cpu_count",lambda:cpu)
        assert equipo.hilos()==hilos

def test_modelo_pesado_avisa_y_rapido_lo_resuelve(tmp_path,monkeypatch):
    monkeypatch.setattr(equipo,"CACHE",tmp_path)
    def crear(nombre):
        p=tmp_path/("models--Systran--faster-whisper-"+nombre)/"snapshots"/"abc"
        p.mkdir(parents=True)
        for f in ("config.json","model.bin","tokenizer.json","vocabulary.txt"):
            (p/f).write_bytes(b"ok")
    crear("medium")
    claves=lambda:[c for c,_ in equipo.diagnostico()["codigos"]]
    assert "pesado" in claves()
    pedidos=[]
    import huggingface_hub
    def bajar(repo_id,**k):
        pedidos.append(repo_id)
        crear("small")
    monkeypatch.setattr(huggingface_hub,"snapshot_download",bajar)
    equipo.preparar("voz")
    assert pedidos==[]
    equipo.preparar("voz",rapido=True)
    assert pedidos==["Systran/faster-whisper-small"]
    assert "pesado" not in claves() and "small" in equipo.diagnostico()["voz"]["modelo"]
    equipo.preparar("voz",rapido=True)
    assert len(pedidos)==1
    d=equipo.diagnostico()
    assert len(d["codigos"])==len(d["avisos"])

def test_edad_ausente_no_da_listo(tmp_path,monkeypatch):
    monkeypatch.setattr(equipo,"CACHE",tmp_path)
    monkeypatch.setattr(equipo,"DIR_EDAD",tmp_path/"edad")
    d=equipo.diagnostico()
    assert not d["listo"] and d["edad"] is None
    assert "puede_iniciar" in d and any(c=="sinedad" for c,v in d["codigos"])

def test_modelo_incompleto_no_se_usa(tmp_path,monkeypatch):
    import pytest
    monkeypatch.setattr(equipo,"CACHE",tmp_path)
    monkeypatch.setattr(equipo,"DIR_EDAD",tmp_path/"edad")
    archivo=tmp_path/"edad"/"onnx"/"model.onnx"
    archivo.parent.mkdir(parents=True)
    archivo.write_bytes(b"descarga cortada")
    with pytest.raises(ValueError):
        equipo.red_edad(archivo)
    assert equipo.local("edad") is None
    assert not equipo.diagnostico()["listo"]

def test_edad_verificada_en_diagnostico(tmp_path,monkeypatch):
    monkeypatch.setattr(equipo,"local",lambda k:tmp_path if k=="edad" else None)
    monkeypatch.setattr(equipo,"version",lambda k:{"onnxruntime":"1.25","faster-whisper":"1.2.1"}.get(k,"2.1"))
    d=equipo.diagnostico()
    assert d["edad"]["modelo"]=="tinylens/age-classifier-small"
    assert d["edad"]["revision"]==equipo.REVISION_EDAD
