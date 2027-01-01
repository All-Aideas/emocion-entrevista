# Emoción entrevista: reglas para cualquier IA

1. Leé `STATUS.md` y `MEMORY.md` antes de cambiar algo. Mirá `git status` y no pises cambios de otra sesión.
2. Cada función nueva o cambiada deja un flag: dónde empezó, dónde terminó o dónde se rompió. Sin claves ni datos personales.
3. Cada función tiene su propia prueba, en el lenguaje del proyecto, con un caso bueno y uno que falle. Se conserva y corre en cada cambio.
4. Si algo falla, buscá la causa con el flag. No repitas intentos a ciegas.
5. Cada variable de entorno va en `.env.example`, sin valores reales. `.env` no se lee ni se sube.
6. Al terminar, actualizá `MATRIZ.md`, `STATUS.md` y `BITACORA.md`. Firmá en la bitácora si sos Claude o ChatGPT.
7. Publicar en producción necesita el OK de César.

## De este proyecto
- Pruebas: `python -m pytest -q test_nucleo.py` dentro de `analisis/` (necesita ffmpeg). Además, `web/qa_web.py` y `web/qa_completo.py` (necesitan Playwright y Chrome). Reproducir el análisis: `python reproducir.py`.
