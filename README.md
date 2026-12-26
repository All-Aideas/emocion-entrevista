# Emoción entrevista
Mide, segundo a segundo y para los dos, la tensión en la voz y en lo dicho en la entrevista de Pedro Rosemblat a Javier Milei (Gelatina, 23/12/2026).

- `docs/index.html`: la web, lista para GitHub Pages, con el video de YouTube como pantalla principal y el rastreo del rostro y de la voz encima. El rastreo pide compartir la propia pestaña (Chrome o Edge de escritorio) y corre en el equipo: no graba ni envía nada. También acepta un archivo de video.
- `emocion_entrevista.ipynb`: el análisis. Corre en Colab con GPU T4 y genera `resultado.json`.
- `abrir.bat`: en Windows, doble clic y se abre en Chrome desde la propia computadora.
- `analisis/`: cálculo, modelos y pruebas. `python -m pytest test_nucleo.py`
- `web/`: plantilla y pruebas de la página. `python qa_web.py` rearma `docs/index.html` y prueba todo, incluido el rastreo.

**No detecta mentiras ni emociones internas.** Compara señales de la voz y del texto con lo habitual de cada persona. El rastreo (MediaPipe Face Landmarker, 478 puntos por cara, y Pose Landmarker para el plano general y los perfiles; Apache 2.0) se ve en vivo sobre la entrevista, con un recorte de cada cara, y no entra en el índice. No mide pulso, pupilas ni sudor.

Audio y hablantes de referencia: [Chequeado](https://chequeado.com/transcripcion-en-vivo/transcripcion/20261223-153634-cf8d). La transcripción completa y el audio no se incluyen en el repo.
