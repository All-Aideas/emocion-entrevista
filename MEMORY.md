# MEMORY
Criterios que no cambian de una versión a otra.

## Modo prensa

- EMO-23. La estimación de edad es un requisito. Para validarla, exigir `edad`
  con revisión y huella, prueba real de inferencia y máscara en la exportación.
  `puede_iniciar` admite uso parcial. No equivale a `listo`. La red puede fallar
  solo en la consola. Comprobar también la vía de descarga oficial por navegador.
  Los pesos se preparan en cada equipo y nunca se suben al repositorio.

- Mantener `prensa/` separado del cálculo de referencia. No aplicar al material nuevo
  los nombres, la ropa, los temas, los pesos ni el reloj del ensayo histórico.
- Se procesa PCM mono a 16 kHz desde AudioWorklet. El atajo de pasar una ruta de audio
  a faster-whisper 1.2.1 falló con PyAV 19 por el argumento metadata_errors.
  El flujo probado entrega un arreglo float32 y no depende de ese atajo.
- La vista y el grabador solo toman el lienzo protegido, incluso si se pierde una cara.
  La banda y los subtítulos están fuera del lienzo. El WebM no incluye audio.
  El contador de cara es temporal. No relacionar pista, identidad y expresión emocional.
- La cámara puede ofrecer audio con la pista de imagen ya finalizada. Mantener el
  micrófono con aviso y soltar todas las pistas al finalizar. Al cambiar de fuente,
  desconectar el reproductor anterior y esperar los cuadros pendientes.
- Los pesos opcionales se descargan en preparación explícita. La inferencia usa recursos
  locales. La cola de subtítulos tiene límite. Conservar los faltantes en los informes.
- El servidor permite rutas fijas, valida origen y limita el tamaño del cuerpo. Los flags
  de `prensa/flags.py` solo anotan nombres y clases de error. En el navegador el estilo
  del cartel de flags está permitido por su hash en la política de contenido.
- Los textos de la pantalla van en `prensa/publico/textos.js`, siempre en los tres idiomas.
  Python manda un código por aviso y la página lo traduce.
- Medium no alcanza para un vivo largo en la compu de César: 12 s por bloque de unos 11 s.
  Para vivos, small (`--rapido`). Los bloques se cortan en una pausa, no a tiempo fijo.
- El ritmo se compara solo dentro de un idioma. Por debajo de 2,5 s los tiempos de Whisper
  inventan aceleraciones.
- Desde el 01/01/2027 la carpeta de la compu está conectada a GitHub y comparten historia: se sube
  directo, con `git pull --ff-only` antes. La historia vieja quedó en `respaldo-compu-20270101`.
- No subir material ni salidas de QA. Verificar el estado de Git y la rama antes
  de integrar cambios. Las historias local y pública eran distintas al iniciar el trabajo.

## Ensayo histórico

**Qué se dice**
- Se mide a los dos, Milei y Rosemblat, con las mismas reglas.
- No se publica un veredicto de verdad o mentira. Lo verificable va al chequeo, con fuentes.
- «Tensión» es un índice de señales observables. «Positivo» describe cómo sonaron, no que estuvieran felices.
- Lo firme es el orden de los temas. Los picos puntuales dependen más del cálculo.

**Cómo se ve**
- Fondo azul. La entrevista es la pantalla principal y arranca desde el comienzo; los momentos son atajos.
- Encima del video va solo el rastreo y los controles. Los recortes de cada cara y la voz van al costado.
- Sonido activado por defecto. Si el navegador lo bloquea, se activa con el primer toque.
- Sobre el reproductor de YouTube no se dibuja nada.

**Cómo se trabaja**
- La página se edita en `web/plantilla.html` y se arma con `web/armar_web.py`. `docs/index.html` no se toca a mano.
- Si cambia `nucleo.py`, `modelos.py` o `test_nucleo.py`, hay que rearmar el notebook: `cd analisis && python armar.py`.
- El flag de Python es `@paso`, sin nombre, y está en `analisis/nucleo.py`. No va en funciones que se llaman por cada cuadro, porque llenan la pantalla, ni en las que entregan cuadros de a uno, porque diría OK antes de empezar.
- Los guiones no hacen nada pesado al importarse, salvo `informe.py`, `datos_alivio.py`, `datos_gestos.py`, `datos_hud.py`, `datos_pagina.py` y `sensibilidad.py`, que leen los datos de la carpeta actual. En las pruebas se usa la carpeta `mini` de `tests/conftest.py`.
- `scripts/qa.js` necesita `scripts/cobertura.js`: van siempre juntos.
- `scripts/qa.js` tiene un cambio propio (`correrPython`, de a 4 a la vez). Si kit-allaideas lo reemplaza, el QA vuelve a tardar unos 2 minutos.
- `ffmpeg` y `ffprobe` se llaman siempre con `programa("ffmpeg")`, nunca por el nombre solo. El QA se comprueba desde PowerShell: Git Bash suma carpetas al PATH y puede dar verde de más.
- `armar.py` necesita `nbformat` (`pip install nbformat`).
- `qa/` no va al repo: cambia en cada corrida. `MATRIZ.md` sí.
- Antes de subir: `python reproducir.py`, las pruebas del cálculo y las de la página.
- Sin reconocimiento facial: posición en el plano general y ropa en los primeros planos.
- El video, el audio y la transcripción completa no van al repo.
