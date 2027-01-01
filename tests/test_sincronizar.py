# @funcion Sincronizar una rama de revisión
# @criterio Solo cambia el clon limpio a la revisión exacta con un padre correcto. Frenar por conflicto, rama ocupada u origen distinto
# @riesgo alto
# @archivos scripts/sincronizar.py
from pathlib import Path

import pytest
from scripts import sincronizar as sync

BASE = 'a'*40
REV = 'b'*40
RAMA = 'revision/cierre-2027-01-01'


@pytest.fixture
def simulado(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    respuestas = {
        'rev-parse':BASE, 'status':'', 'branch':'main', 'remote':'git@github.com:equipo/demo.git',
        'for-each-ref':'', 'rev-list':REV+' '+BASE, 'diff':'M\tsrc/app.py',
        'ls-remote':BASE+'\trefs/heads/main\n'+REV+'\trefs/heads/'+RAMA,
    }
    eventos = []

    def git(carpeta, *args):
        eventos.append(args)
        if args[:2] == ('rev-parse','--show-toplevel'):
            return str(Path.cwd())
        if args[0]=='switch':
            respuestas.update({'branch':RAMA, 'rev-parse':REV})
        return respuestas.get(args[0],'')

    monkeypatch.setattr(sync,'git',git)
    return respuestas, eventos


def revisar(aplicar=False):
    return sync.sincronizar(Path.cwd(),'equipo/demo','main',BASE,REV,aplicar)


def test_simular_no_escribir(simulado):
    assert 'lista' in revisar()
    assert not any(x[0] in ('fetch','switch') for x in simulado[1])


def test_aplicar_una_vez(simulado):
    assert 'verificada' in revisar(True)
    assert 'verificada' in revisar(True)
    cambios=[x for x in simulado[1] if x[0]=='switch']
    assert len(cambios)==1 and '--no-overwrite-ignore' in cambios[0] and cambios[0][-1]==REV


@pytest.mark.parametrize('orden,valor', [
    ('status','?? nuevo.txt'),('status',' M archivo'),('rev-parse','d'*40),('branch','otra'),
    ('remote','https://github.com/otro/demo'),('for-each-ref',RAMA),('ls-remote',''),
    ('rev-list',REV+' '+'c'*40),('diff','A\t.env.local'),('diff','M\tdatos/.env'),
])
def test_conflicto_frena(simulado,orden,valor):
    simulado[0][orden]=valor
    with pytest.raises(sync.Conflicto):
        revisar(True)
    assert all(x[0]!='switch' for x in simulado[1])


def test_cambio_durante_descarga(simulado,monkeypatch):
    original=sync.git
    def tocar(carpeta,*args):
        if args[0]=='fetch':
            simulado[0]['status']=' M manual.md'
        return original(carpeta,*args)
    monkeypatch.setattr(sync,'git',tocar)
    with pytest.raises(sync.Conflicto):
        revisar(True)
    assert all(x[0]!='switch' for x in simulado[1])
