# BITÁCORA
Qué se decidió y qué se corrigió. Lo nuevo va arriba. Lo que no tiene fecha es del 26/12/2026.

## 02/01/2027 · El QA ve las funciones sin probar · 🟠 Claude

- 🟢 ChatGPT mostró tres casos que el QA dejaba pasar: una función sin prueba ni flag al lado de otra
  que sí tenía, un `flag(` escrito dentro de un texto y un paso que ninguna prueba usaba. Tenía razón.
- `scripts/cobertura.js` mide qué funciones se ejecutan de verdad en las pruebas de Node y de Python.
  Los seis casos quedaron en `tests/cobertura.test.js`.
- Acá es un aviso y no frena: hay 19 funciones que ninguna prueba ejecuta, casi todas de modelos pesados,
  del notebook y de las pruebas de navegador. Frena sólo con `{ "estricto": true }` en `qa.config.json`.
- Límite: el código que corre en el navegador figura como «sin medir». Ejecutarse no prueba que esté bien.
- Sigue: correr `node scripts/qa.js` en la compu de César, que actualiza `MATRIZ.md`.

## 01/01/2027 · EMO-23 · Corrección de cierre · 🟢 ChatGPT

- Error mío. Marqué hecha la detección de posibles menores sin probar los pesos reales.
  Traté la protección general y las pruebas simuladas como evidencia suficiente. El
  requisito original seguía vigente. Reabrí la tarea y corregí la guía de instalación.
- La consola dio error de resolución de nombre 11001. Descargué el modelo oficial en
  navegador, confirmé la huella, lo instalé localmente y verifiqué la inferencia.
  Un archivo truncado o ausente ahora deja el equipo en modo parcial.
- Se probó el video protegido en Chrome con un rostro de control y con un aviso
  simulado. No se midió precisión en menores. Sigue pendiente la prueba del usuario
  sobre la entrevista y el control de campo del vivo.

## 01/01/2027 · Protocolo de validación en inglés · 🟠 Claude

- Caso elegido: Jensen Huang ante el Senado, 3/12/2026. Es el único testigo que figura y se lo ve de frente.
- `scripts/precision.py` mide el error por palabra y avisa si se perdió un «no».
- Lectura de labios: hay código y papers, pero el error ronda 39 % fuera del laboratorio. Queda como experimento aparte.
- Sigue: prueba local de César el 2/1 y cargar los resultados en `VALIDACION.md`.

## 01/01/2027 · Revisión del modo prensa · 🟠 Claude

- Se revisó la rama `prensa-local-rji` (41d17c5) y la segunda tanda de ChatGPT que había quedado
  solo en la carpeta: diagnóstico de fallas con archivo y línea, pruebas de pantalla, QA más
  estricto y `scripts/sincronizar.py`. Se sube todo junto.
- **Error corregido:** «This isn't good» salía positivo. Tampoco se entendían «keine», «aucun»
  o «nem», y un saludo contaba como opinión positiva.
- **Error corregido:** en francés, italiano e inglés aparecían como temas «c'est», «l'eau» o
  «we're». El hindi se partía en letras y el chino contaba frases enteras como palabras.
- **Error corregido:** una cara repartida entre 3-9 y 10-19 años quedaba «incierta» y no
  «posible menor». La imagen siempre estuvo difuminada.
- **Error corregido:** los subtítulos usaban 4 hilos fijos y tardaban más que el audio. Ahora
  usan hasta 8, se avisa antes de un vivo con medium y `--rapido` suma el modelo liviano.
- El audio se corta en una pausa y no cada 10 segundos exactos, que partía palabras.
- Nuevo: ritmo en palabras por minuto, comparado solo dentro del mismo idioma.
- Nuevo: pantalla en español, inglés y portugués. RJI pide que la use cualquier periodista de EE. UU.
- No se tocaron el artifact, `docs/` ni el cálculo del ensayo original.

## 01/01/2027 · Modo prensa · ChatGPT

- EMO-22. Se separaron el análisis de señal, la transcripción multilingüe con glosario
  y la polaridad textual. Se pueden revisar tiempos, expresiones frecuentes, posibles
  muletillas y repeticiones. Subtítulos SRT, métricas CSV e informe JSON reproducible.
- EMO-23. Se conectaron archivo, cámara y captura de pestaña. YouTube se abre desde
  un enlace validado y requiere compartir audio. Se protege toda la vista porque una
  cara podría pasar inadvertida. Se agregaron avisos de edad y postura opcionales.
  Se corrigió la pérdida de cámara durante la captura y el cierre con cuadros pendientes.
- EMO-24. Diagnóstico sin descargas, arranque local, instrucciones para asistentes y
  prueba de navegador repetible. Las versiones de GitHub y la carpeta diferían.
  Se preservó el ensayo histórico, con las pruebas y flags de la copia local.
- Se probó con señal conocida, voz sintética ES/EN y un clip de control. No hay evidencia
  suficiente para inferir nerviosismo, edad legal o identidad. Queda ensayar con
  periodistas y material autorizado, comprobar modelos opcionales y medir latencia
  sostenida. El permiso de Gelatina sigue pendiente.

## 2027-01-01
- **Claude:** se completó la base del proyecto (documentos y reglas). No se tocó código.
- **ChatGPT:** revisó los documentos contra el código; Claude corrigió lo que marcó.

## 27/12/2026 — Pruebas y flags en todo el código
- Cada función tiene su archivo en `tests/`. Las 23 pruebas del cálculo siguen en `analisis/test_nucleo.py`, sin aflojar: los archivos nuevos las usan y suman casos.
- Los guiones de `analisis/`, `web/` y `reproducir.py` usan el `paso` de `nucleo.py`. Para eso, lo que corría suelto pasó a funciones. **Ningún cálculo cambió:** los datos generados antes y después son idénticos.
- `armar.py` ahora lee los archivos como UTF-8; en Windows rompía los acentos del notebook. Los archivos de datos también se guardan en UTF-8. El notebook se rearmó.
- `scripts/qa.js` corre las pruebas de Python de a 4 a la vez: de 117 a 51 segundos. El control automático corta a los 120. Controla lo mismo que antes.
- **Error corregido:** 3 pruebas fallaban desde PowerShell y en el control automático. `ffmpeg` está en la carpeta `bin` del usuario, que Git Bash mira sola y Windows no. Ahora `programa()`, en `nucleo.py`, busca en los dos lugares y avisa si falta.
- `pytest.ini` apaga un complemento que no se usa: cada archivo arranca más rápido.
- Qué sigue: probar el rastreo con el video real y las pruebas de Chrome (ver `STATUS.md`).

## Análisis
- El primer índice usaba percentiles e inflaba el ruido de los tramos tranquilos. Se cambió por una escala en desvíos propios, con su prueba.
- Los picos caían en silencios por el suavizado. Ahora solo cuentan cuando la persona habla.
- **Error corregido:** el final de cada frase se convertía dos veces de reloj y quedaba hasta 111 segundos corrido. Cambió la conclusión: el tema con el índice más alto de Milei es Lali, no ANDIS. Hay una prueba para que no vuelva a pasar.
- Los tiempos estaban corridos entre 1 y 4 segundos. Se alinearon con el sonido original y aparecieron 17 cortes en el audio público. Un pico pasó de 0:51:02 a 0:51:36; las conclusiones no cambiaron.
- Reproducción desde el audio en otra máquina de Colab: 12 de 12 picos.
- Hallazgo: al hablar de Palermo, Milei sonrió y su voz casi no se movió. La activación no distingue enojo de entusiasmo.
- Se sumó `sensibilidad.py`: 200 combinaciones de pesos y una prueba quitando cada señal.

## Rastreo
- MediaPipe sobre el archivo de la entrevista. Los nombres fueron correctos en los 26 cuadros revisados a ojo.
- Entrevista completa a 6 cuadros por segundo. Los huecos de hasta 1 segundo se completan uniendo la pose anterior con la siguiente.
- Se sacó del código una prueba inicial de emociones por el rostro, con reconocimiento facial, que no se usó en ningún resultado publicado.

## Página
- La primera versión mostraba paneles sobre el video. Se rehízo con la entrevista como pantalla principal.
- Primero se publicaron fragmentos; ahora está la entrevista completa, cortada en 145 partes en los momentos más silenciosos para que no se note el paso.
- La versión publicada usa una copia comprimida, de la misma resolución, porque el límite por artifact es de 256 MB.
- El panel de la voz pasó al costado del video, debajo de las caras.
- El gráfico de la voz mostraba el promedio de cada frase y 8 segundos por adelantado, y parecía desfasado. Ahora usa el volumen real (`analisis/datos_volumen.py`): 25 milésimas de diferencia con lo que suena, medido en Chrome.
- Un solo comando, `analisis/completo.py`, prepara la entrevista completa para verla en localhost.

## Repositorio
- Licencia MIT para el código, elegida por César. La entrevista y los modelos conservan las suyas.
- Un diseño anterior, más sobrio, quedó en la rama `diseno-sobrio`.
- Se quitó la publicación en Firebase, que no se usaba.
