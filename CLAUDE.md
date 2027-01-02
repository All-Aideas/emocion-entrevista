# Emocion Entrevista — instrucciones para agentes (Codex, Cursor, Gemini CLI, Claude Code…)

## Instalar para una redacción

Si alguien pide instalar, probar o abrir el modo prensa, usá esta sección. No requiere
modificar el código, vincular Notion, editar datos ni publicar nada.

1. Entrá en la carpeta que contiene `iniciar.py`. Si el usuario te dio solo un enlace,
   cloná la rama que compartió en una carpeta nueva. No reemplaces una copia con cambios.
   Si falta Git, sirve extraer el ZIP de esa rama.
2. Buscá primero `.venv/Scripts/python.exe` en Windows o `.venv/bin/python` en macOS/Linux.
   Si no existe, probá `python --version`, `py -3.12 --version` o `python3 --version`.
   Si falta, indicá cómo obtener Python 3.12 de 64 bits desde python.org. No desactives
   protecciones del sistema ni cambies políticas de ejecución.
3. Con ese intérprete ejecutá `python iniciar.py --check`. En todos los comandos usá la ruta
   del intérprete elegido en lugar de python si corresponde. El chequeo solo lee estado local.
   Informá Python, módulos faltantes o incompatibles, CPU, RAM disponible, disco y modelos.
   Si devuelve 3, puede arrancar en modo parcial. Prepará la edad con
   `python iniciar.py --preparar-edad`, repetí el chequeo y verificá el campo
   `edad`. Si la descarga falla, seguí la sección «Verificar edad» de PRENSA.md.
   No des por terminada esa función con pruebas simuladas o solo con la imagen difuminada.
   Si listo es verdadero, reutilizá el entorno. Una GPU, ffprobe y Node son opcionales para prensa.
4. Si faltan paquetes o son incompatibles, explicá lo que vas a descargar. Creá un entorno con
   `python -m venv .venv` si hace falta. Desde ese momento usá su intérprete explícito,
   sin activar scripts ni instalar en el sistema. Ejecutá `python -m pip install -r requirements-prensa.txt`.
   Instalá la extensión de gestos con `python -m pip install -r requirements-rastreo.txt` si la piden.
5. Volvé a comprobar. Para subtítulos y aviso de edad usá `python iniciar.py --preparar`
   si faltan y hay conexión. Reutiliza los modelos locales. Si falla una descarga,
   informá la función faltante y probá el resto. El modo acústico funciona sin pesos.
   Para vivos, si `--check` avisa que el modelo es pesado, ofrecé `python iniciar.py --rapido`, unos 490 MB.
   La polaridad neuronal es opcional y pesada. Solo si se solicita, usá el entorno virtual,
   `python -m pip install -r requirements-prensa.txt -r requirements-texto.txt` y
   `python iniciar.py --texto`. No pegues claves ni uses servicios remotos para analizar material.
6. Ejecutá `python iniciar.py`. Dejá el proceso activo y comprobá el enlace 127.0.0.1 que
   imprime y la respuesta de /estado. Guiá al usuario hasta Archivo o Compartir pestaña.
   El usuario elige la pestaña, autoriza el micrófono y confirma que puede usar la fuente.
   No accedas a cámaras o material real para probar. Para cerrar, Ctrl+C desde esa terminal.
7. Devolvé el enlace, qué funciona, qué se probó y qué quedó pendiente. Los lanzamientos
   siguientes en Windows se hacen con doble clic en `prensa.bat`. No tocar `abrir.bat`,
   que abre el ensayo histórico. Para QA y límites editoriales leé `PRENSA.md`.

## Coordinación entre copias

Antes de cambiar código, mirá `git status` y compará la rama compartida. No pises
cambios de otra sesión. Registrá en la bitácora qué agente trabajó y qué verificó.
Documentá el nombre de cada variable de entorno nueva, sin valores privados.
Publicar en producción requiere autorización de César.


Proyecto creado con **kit-allaideas** (2026-12-27). Antes de cambiar algo, leé `SPEC.md` (qué se construye y cómo se sabe que está bien), `STATUS.md` (qué está hecho), `MEMORY.md` (decisiones y trampas) y las últimas entradas de `BITACORA.md`.

**Mantener en paralelo:** `CLAUDE.md` y `AGENTS.md` tienen las mismas reglas. Si cambiás una, cambiá la otra en el mismo commit.

## Forma de trabajo: spec-driven
1. **Spec primero**: lo que se construye está en `SPEC.md` con **criterios de aceptación**. Si algo cambia, se cambia la spec antes que el código (skill `kit-allaideas:spec`).
2. **Plan en tareas chicas** → tablero de Personal Notion (proyecto **Emocion Entrevista**, clave **EMO**) con el skill `kit-allaideas:notion-tareas`.
3. **Por cada tarea**: `empezar EMO-n` → primero el test del criterio de aceptación → código → QA en verde → commit con `EMO-n` en el mensaje → `terminar EMO-n`.

## Reglas generales
1. **Flags en cada función**: toda función que hace algo va envuelta con `paso('Nombre', fn)` de `src/flags.js` (Python: `@paso("Nombre")` de `src/flags.py`; otro lenguaje: hacé su equivalente con el mismo formato). Así se ve hasta dónde llegó y dónde se rompió: cartel en el navegador, consola y `qa/recorrido.log`. Los errores manejados van con `flag(err, 'qué hacía')`. Nunca tragar un error en silencio. Se anotan nombres, nunca datos.
   - En una página, cargá `src/flags.js` antes que el resto (en un artifact de un solo archivo, pegalo adentro).
   - Cuando algo no anda, **primero leé el recorrido** y arreglá ahí. No pruebes cambios a ciegas.
2. **QA en código, no loop engineering**: una función = un archivo de prueba en `tests/` que se conserva para siempre (Login → `tests/login.test.js`), en el lenguaje del proyecto, con `@funcion`, `@criterio`, `@riesgo` y `@archivos` arriba (formato en `scripts/qa.js`).
   - Primero la prueba, después el código. La prueba comprueba lo que hace la función: el caso bueno, el malo y el borde. Nada de pruebas que pasan siempre.
   - Corre sola en cada cambio. Si un cambio borra una función registrada o le saca pruebas, el QA falla: **se perdió la funcionalidad**. Se arregla el código; nunca se borra ni se afloja la prueba para que pase.
   - `--quitar` sólo si el dueño dijo que esa función se va.
   - `MATRIZ.md` (matriz de pruebas y de riesgo) se arma sola. No se edita a mano. Fallas en `qa/flags.json`.
3. **Docs al día** (en cada cambio de código; el plugin lo controla y los copia solo a Personal Notion): `BITACORA.md` (qué se hizo, por qué, qué sigue; lo nuevo arriba), `STATUS.md` (hecho / no verificado / pendiente), `MEMORY.md` (decisiones y trampas), `README.md` si cambia cómo se usa, y `CLAUDE.md` + `AGENTS.md` si cambian las reglas.
4. **Git**: un commit en español por iteración (QA en verde + docs al día). Push al repo de GitHub con `kit-allaideas:subir-github`. **El repo lo crea el dueño en GitHub** (con su privacidad y permisos): nunca crear repos ni cambiar su visibilidad.
5. **Interfaz**: si el proyecto tiene UI, usá las skills de diseño instaladas (Taste Skill para crear, Impeccable para pulir, better-interface para revisar). Nada de texto de relleno ni datos inventados; accesibilidad y responsive.

## Seguridad
- Nunca leer ni commitear archivos `.env*` (como mucho, listar nombres de variables). `.gitignore` ya los excluye.
- Sin dependencias nuevas sin avisar al dueño.

## Comandos
- `node scripts/qa.js` — QA y `MATRIZ.md`. Node y Python andan solos (para otro stack, `qa.config.json` con `{ "cmd": "npm test" }`).
- Ensayo original. Dentro de `analisis/`, ejecutá `python -m pytest -q test_nucleo.py` con FFmpeg.
  Desde la raíz, ejecutá `python reproducir.py`. Las pruebas `web/qa_web.py` y
  `web/qa_completo.py` requieren Chrome, Playwright y los recursos de prueba históricos.
- Modo prensa. Usá `python scripts/probar_prensa.py` con el entorno detallado en `PRENSA.md`.
