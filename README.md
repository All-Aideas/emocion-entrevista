# Emoción entrevista
Mide, segundo a segundo y para los dos, la tensión en la voz y en lo dicho en la entrevista de Pedro Rosemblat a Javier Milei (Gelatina, 23/12/2026). Muestra la entrevista con el rastreo de los rostros encima.

**No detecta mentiras ni emociones internas.** Compara señales de la voz y del texto con lo habitual de cada persona.

## Ver la página
Hace falta Python 3.11 o más nuevo y Chrome de escritorio.

1. `git clone https://github.com/All-Aideas/emocion-entrevista` y entrá en la carpeta.
2. En Windows, doble clic en `abrir.bat`. En Mac o Linux: `cd docs && python3 -m http.server 8765` y abrí http://localhost:8765
3. Tocá **Ver con rastreo** y aceptá compartir esa pestaña con su audio.

La página captura su propia pestaña y la analiza en tu equipo: no graba ni envía nada. Abrir `index.html` directo, sin servidor, no funciona.

## Obtener el mismo resultado
**Rápido, sin GPU (menos de un minuto):**

```
pip install -r requirements.txt
python reproducir.py
```

Recalcula el índice, los promedios, los picos y la página desde `analisis/medidas.json`, y los compara con lo publicado. Tiene que terminar en "Mismo resultado que el publicado".

**Desde el audio (Google Colab, GPU T4 gratuita):**

1. Abrí `emocion_entrevista.ipynb` en Colab: Archivo → Subir notebook.
2. Entorno de ejecución → Cambiar tipo → GPU T4. Después, Ejecutar todo. Baja solo el audio que publica Chequeado.
3. Al final se descarga `resultado.json`. En la carpeta del proyecto: `python reproducir.py ruta/a/resultado.json`

Lo repetimos de cero el 26/12/2026 en otra máquina de Colab: 12 de 12 picos y 0,00 puntos de diferencia por tema. Con otras versiones puede variar apenas, y el comando dice cuánto.

## Grabar el rastreo
Con la página abierta en `http://localhost:8765/?grabar=16`, el botón recorre los momentos clave y descarga `rastreo.json`: solo los puntos de las caras y sus medidas, nunca la imagen. Si ese archivo está junto a `index.html`, el artifact arranca solo con esa pantalla.

## Cómo se calcula
1. **Texto:** Whisper turbo, con el tiempo de cada palabra.
2. **Quién habla:** huella de voz ECAPA (SpeechBrain), entrenada con los hablantes que marca Chequeado. Acierta el 99,9% (Milei) y el 100% (Rosemblat) en tramos de control.
3. **Voz:** volumen y altura con Praat; activación y valencia con wav2vec2 de audEERING.
4. **Texto negativo:** RoBERTuito.
5. **Índice:** cada señal se mide contra lo habitual de esa misma persona. 50 es lo habitual y 88, unos dos desvíos. Pesos usados en lo publicado: activación de la voz 33%, volumen 20%, texto negativo 20%, tono 13% y valencia de la voz 13% (redondeados). Los elegimos nosotros: no salen de una validación científica. En `PESOS`, en `analisis/nucleo.py`, figura además el rostro, que no se usó; sin él, los demás se reparten el total.
6. **Alivio:** cuánto baja la tensión en los 4 minutos que siguen a un cambio de tema. **Momentos positivos:** voz con valencia más alta y texto menos negativo que lo habitual.

El rostro (MediaPipe Face Landmarker, 478 puntos, y Pose Landmarker para el plano general) se ve en vivo y no entra en el índice. No mide pulso, pupilas ni sudor. Quién es quién sale de dónde está sentado cada uno y de la ropa, sin reconocimiento facial.

## Publicar
En Windows, doble clic en `publicar.bat`. Sube `docs/` a https://emocion-entrevista.web.app con Firebase Hosting.

## Rastreo sobre el archivo
Con una copia propia del video: `python analisis/rastreo.py momentos VIDEO SALIDA analisis/momentos.json` arma los fragmentos con su rastreo, y `todo` mide los gestos de la entrevista completa. Necesita `pip install mediapipe opencv-python-headless` y ffmpeg.

**Entrevista completa, como en el artifact.** Con ffmpeg y tu copia del video, desde la raíz del proyecto (en Linux, Mac o WSL):

```
V=ruta/al/video.mp4; C=salida; mkdir -p $C
python analisis/completo.py rastrear $V $C 0 1
ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 $V | tr -d , > $C/keys.txt
ffmpeg -i $V -vn -ac 1 -ar 8000 -f s16le $C/a.raw
ffmpeg -i $V -an -vf "scale=160:90,select='gt(scene,0.25)',showinfo" -f null - 2>&1 | grep -o "pts_time:[0-9.]*" | cut -d: -f2 > $C/cortes.txt
python analisis/armar_completo.py $V $C
```

Deja en `salida/completo/` el video en partes de un minuto y el rastreo de cada una. La página las usa si esa carpeta está junto a `index.html` dentro de un artifact de Claude.

## Qué pasa si cambian los pesos
`python analisis/sensibilidad.py` repite el cálculo con otros pesos.

- **200 combinaciones al azar, con cada peso movido hasta un 50%:** Lali fue siempre el tema con el índice más alto para los dos. De los 7 picos de cada uno se mantienen, en promedio, 5,5 de Milei y 6,6 de Rosemblat. El pico más alto de Milei no cambió nunca; el de Rosemblat se mantuvo en el 73% de los casos.
- **Quitando una señal por vez:** Lali sigue primero, salvo sin el volumen, donde pasa al segundo lugar detrás de Economía y guerra.
- **Sin el modelo de voz entrenado en inglés:** Lali sigue primero para los dos, pero se mantienen solo 3 de los 7 picos de Milei y 4 de los 7 de Rosemblat.

El tema con el índice más alto es un resultado firme. Los picos puntuales dependen más de cómo se calcula.

## Límites
- «Tensión» es el nombre del índice: resume señales de la voz y del texto. No es una medida del estado interno de nadie.
- Es una sola entrevista. No alcanza para generalizar ni para comparar a uno con el otro.
- El modelo de activación y valencia de la voz se entrenó con habla en inglés y no lo validamos en español rioplatense. Aporta el 47% del índice.
- Faltan unos 8 minutos que no están en el audio disponible.
- Los tiempos se ajustaron con el sonido original. Cuando los dos se pisan, alguna frase puede quedar asignada al otro.
- La activación sube con el enojo y también con el entusiasmo: hablando de Palermo, Milei sonrió y su voz marcó 49.

## Carpetas
- `docs/`: la página lista, con los modelos de MediaPipe (Apache 2.0).
- `analisis/`: cálculo, datos y pruebas (`python -m pytest test_nucleo.py`, necesita ffmpeg).
- `web/`: plantilla. `python web/armar_web.py` rearma la página; `qa_web.py` la prueba con Playwright.

Probado con Python 3.13.18, numpy 2.5.3 y pandas 3.0.5.

El modelo de voz de audEERING es solo para investigación y uso no comercial (CC BY-NC-SA 4.0). Los demás modelos tienen sus propias licencias.

Audio y hablantes de referencia: [Chequeado](https://chequeado.com/transcripcion-en-vivo/transcripcion/20261223-153634-cf8d). El audio y la transcripción completa no se incluyen.
