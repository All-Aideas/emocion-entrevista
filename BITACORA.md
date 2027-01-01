# BITÁCORA
Qué se decidió y qué se corrigió. Todo es del 26/12/2026.

## 2027-01-01
- **Claude:** se completó la base del proyecto (documentos y reglas). No se tocó código.
- **ChatGPT:** revisó los documentos contra el código; Claude corrigió lo que marcó.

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
