"""Traer una revisión verificada sin modificar la rama base. Solo lee salvo --aplicar."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

RAMA = 'revision/cierre-2027-01-01'


class Conflicto(RuntimeError):
    """Mensaje apto para mostrar. No reenviar stderr, URLs, rutas o credenciales."""


def exigir(ok, motivo):
    if not ok:
        raise Conflicto(motivo)


def git(carpeta, *args):
    from prensa.flags import flag
    flag(None, 'git '+args[0], 'INICIO')
    try:
        res = subprocess.run(['git','--no-optional-locks','-C',str(carpeta), *args],
                             env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'never'},
                             stdin=subprocess.DEVNULL, capture_output=True, encoding='utf8',
                             errors='replace', timeout=90)
        exigir(res.returncode == 0, 'Git no pudo completar '+args[0]+'. Revisá el clon, los permisos y la conexión.')
    except (OSError, subprocess.SubprocessError) as exc:
        flag(exc, 'git '+args[0])
        raise Conflicto('Git no disponible o fuera de tiempo en '+args[0]) from exc
    flag(None, 'git '+args[0], 'OK')
    return res.stdout.strip()


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prensa.flags import paso


@paso
def sincronizar(carpeta, repo, rama_base, base, revision, aplicar=False):
    exigir(re.fullmatch(r'[\w.-]+/[\w.-]+',repo) and rama_base in ('main','master')
           and all(re.fullmatch('[0-9a-f]{40}',s) for s in (base,revision)) and revision!=base,
           'Falta el repositorio, la base o la revisión exacta.')
    exigir(carpeta.is_dir(), 'No existe la carpeta del clon.')
    exigir(not any(os.getenv(k) for k in ('GIT_DIR','GIT_INDEX_FILE','GIT_WORK_TREE','GIT_COMMON_DIR')),
           'Hay una ubicación de Git forzada por el entorno.')
    exigir(Path(git(carpeta,'rev-parse','--show-toplevel')).resolve()==carpeta.resolve(),
           'La carpeta no es la raíz del clon.')
    exigir(not git(carpeta,'status','--porcelain','--untracked-files=all'), 'Hay trabajo local pendiente.')
    origen=git(carpeta,'remote','get-url','origin')
    exigir(re.fullmatch(r'(?:https://github\.com/|git@github\.com:)'+re.escape(repo)+r'(?:\.git)?',origen,re.I),
           'El origen no corresponde al repositorio esperado.')
    actual=git(carpeta,'branch','--show-current')
    head=git(carpeta,'rev-parse','HEAD')
    if actual==RAMA and head==revision:
        return 'Revisión local verificada.'
    exigir(actual==rama_base and head==base, 'La rama actual o su commit difieren de la base.')
    exigir(not git(carpeta,'for-each-ref','--format=%(refname)','refs/heads/'+RAMA),
           'La rama local de revisión ya existe. Se conserva.')
    for marca in ('MERGE_HEAD','rebase-merge','rebase-apply','CHERRY_PICK_HEAD','REVERT_HEAD','BISECT_START','sequencer'):
        ruta=git(carpeta,'rev-parse','--git-path',marca)
        exigir(not (carpeta/ruta).exists(), 'Hay una operación de Git en curso.')
    original='refs/heads/'+rama_base
    nueva='refs/heads/'+RAMA
    referencias=git(carpeta,'ls-remote','--refs','origin',original,nueva)
    exigir(set(referencias.splitlines())=={base+'\t'+original,revision+'\t'+nueva},
           'Cambió GitHub desde la revisión. Actualizá la auditoría.')
    if not aplicar:
        return 'Base lista para revisar. Sin cambios.'
    git(carpeta,'fetch','--no-tags','--no-recurse-submodules','--no-write-fetch-head','--refmap=','origin',nueva)
    exigir(git(carpeta,'rev-list','--parents','-1',revision)==revision+' '+base,
           'El cambio no es un único commit sobre la base auditada.')
    diff=git(carpeta,'diff','--no-renames','--name-status',base,revision)
    for linea in diff.splitlines():
        tipo,_,nombre=linea.partition('\t')
        exigir(tipo in ('M','A') and nombre and '"' not in nombre and
               not any(p.lower().startswith(('.env','.git','privado','secrets','credentials')) and p!='.github'
                       for p in nombre.split('/')), 'El cambio toca rutas protegidas, elimina o sustituye archivos.')
    # Volver a consultar el clon y las dos referencias justo antes del cambio.
    exigir(sincronizar(carpeta,repo,rama_base,base,revision).startswith('Base lista'),
           'El clon cambió durante la descarga.')
    git(carpeta,'switch','--no-overwrite-ignore','--no-track','-c',RAMA,revision)
    exigir(git(carpeta,'rev-parse','HEAD')==revision and git(carpeta,'branch','--show-current')==RAMA
           and not git(carpeta,'status','--porcelain','--untracked-files=all'),
           'Revisá el estado final de la copia. No se hará ningún cambio adicional.')
    return 'Revisión local verificada. Para volver con el árbol limpio usá git switch '+rama_base+'.'


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('carpeta',type=Path)
    cli.add_argument('repo',help='propietario/nombre en GitHub')
    cli.add_argument('rama',choices=['main','master'])
    cli.add_argument('base',help='SHA completo auditado de la rama base')
    cli.add_argument('revision',help='SHA completo de la revisión')
    cli.add_argument('--aplicar',action='store_true',help='Crear y abrir la rama si pasan todos los controles')
    p=cli.parse_args()
    try:
        print(sincronizar(p.carpeta,p.repo,p.rama,p.base,p.revision,p.aplicar))
    except Conflicto as exc:
        sys.exit('FRENO · '+str(exc))
