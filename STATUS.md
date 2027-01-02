# Estado · 1 de enero de 2027

## QA por función · 02/01/2027 · Claude

- Hecho: `node scripts/qa.js` avisa qué funciones no ejecuta ninguna prueba y ya no acepta un flag escrito como texto.
- Comprobado en Linux. Las pruebas del verificador pasan; 10 pruebas de video y navegador no corrieron bien en ese equipo,
  igual que antes del cambio.
- Falta: correrlo en la compu de César (Windows) y decidir cuáles de las 19 funciones sin ejecutar necesitan prueba.

## EMO-23 · Corrección de ChatGPT

Revisión local con 244 de 244 pruebas en 48 funciones. El clip de voz en inglés
exportó JSON, CSV, SRT y WebM y registró la revisión del modelo. La prueba de
rostro y máscara usó un video de control independiente.

La primera revisión dio por cerrada la detección de posibles menores sin cargar el
modelo. La descarga por consola fallaba. Se verificó el archivo oficial por SHA-256,
se instaló en la copia de trabajo y se ejecutó en CPU. El servidor recibió una imagen
de prueba de scikit-image y devolvió una cara con estado «incierto». La prueba de
Chrome verificó la cobertura de la cara y la pérdida de detalle en todos los cuadros
del WebM. El caso «posible menor» también se probó con una respuesta simulada.
Falta medir aciertos y omisiones en material autorizado con edades conocidas.

## Revisión de Claude · 01/01/2027

**Comprobado**
- `node scripts/qa.js`: 238 de 238 pruebas, 48 funciones.
- `python reproducir.py`: mismo resultado que el publicado.
- Chrome con voz sintética y Whisper medium real. Archivo en español de 28 s y vivo simulado en
  inglés de 27 s, sin tramos perdidos. Pantalla en tres idiomas a 1440, 768 y 390 px.

**Con límites**
- Vivo con medium: unos 12 s de proceso por bloque de unos 11 s con el idioma elegido, y más en
  automático. En una transmisión larga se atrasa. El modelo liviano no se descargó ni se midió.
- Portugués, francés, alemán e italiano: probados con texto, no con audio.

**Falta**
- Modelos reales de XLM-T y MediaPipe. Vivo real de YouTube, cámara física y sesión larga.
- Separar quién habla. El modo prensa mide la mezcla completa.
- Validación en inglés con la audiencia de Huang. Protocolo listo en `VALIDACION.md`, sin medir.
- Prueba de César en su equipo antes de tocar el artifact. EMO-14 y EMO-16 siguen abiertas.

## Modo prensa · EMO-22, EMO-23 y EMO-24

**Listo para revisión técnica.** La interfaz se inicia con `prensa.bat` o
`python iniciar.py`. [Guía de uso y método](PRENSA.md). No se modificó la publicación
del ensayo original. No se envió una postulación.

**Comprobado en Windows con Python 3.12 y Chrome de escritorio.**

- El diagnóstico identificó 16 procesadores lógicos, 13,7 GB de RAM, FFmpeg y
  faster-whisper medium en caché. No hace falta ffprobe para el modo prensa.
- Prueba acústica con tono de 180 Hz. Al subir la amplitud de 0,06 a 0,42 en el
  segundo 6, el nivel pasó de −27,5 a −10,5 dBFS. La marca cayó en el segundo 6.
- Audio sintético en español e inglés con el modelo real. Identificó ambos idiomas
  en automático y conservó dos menciones de «agua potable» y «water quality».
  Ejemplos breves. El tiempo en automático fue de unos 16 s por clip en CPU.
- Archivo MP4 de prueba, pausa, reanudación, devolución de tiempos, búsqueda por
  instante, JSON, CSV, SRT y WebM sin audio. Ancho móvil emulado de 390 px.
- Captura de pestaña y cámara simuladas, incluyendo pérdida de imagen y continuación
  con micrófono, señal de cámara sintética y liberación de pistas. Se comprobó la
  cascada frontal con foto de prueba. La vista completa está protegida por defecto.
- `python reproducir.py` volvió a coincidir en los seis controles de la publicación.
- `node scripts/qa.js` pasó 156 de 156 pruebas de 39 funciones. Resultados de QA por
  función en [MATRIZ.md](MATRIZ.md). El registro previo de GitHub reportaba 23/23
  pruebas del núcleo. No se repitieron los guiones de navegador del reproductor
  histórico que requieren el video original.

**Pendiente de campo.** La red de prueba no resolvió Hugging Face. Las integraciones
de XLM-T y MediaPipe se probaron con dobles, sin ejecutar sus pesos reales en
el modo prensa. Faltan una instalación limpia con Internet, un vivo real de YouTube,
cámara física, sesión larga, entrevistas con voces superpuestas y validación por idioma
y acento. No usar las estimaciones para identificar menores ni atribuir estados internos.
No se realizó una segunda entrevista real (EMO-14) ni la validación amplia (EMO-16).

## Ensayo publicado · estado previo del 27 de diciembre de 2026

**Listo**
- Página pública con la entrevista completa (2:20:54) y el rastreo encima: https://claude.ai/artifact/XDWChVTjZFfzvu1VQ791gc (versión 1798304140-a88d). El código es el de `docs/index.html`.
- La misma página en localhost, con YouTube o con una copia propia del video (`analisis/completo.py`).
- Índice de los dos, picos, preguntas, momentos tranquilos, sonrisas y 14 datos chequeados.
- `reproducir.py` da el mismo resultado que el publicado.
- Prueba de sensibilidad de los pesos.
- Licencia MIT para el código.

**Pruebas**
- `node scripts/qa.js`: 105 pruebas, 30 funciones, todo el código con prueba y flags (27/12), comprobado desde PowerShell. El detalle está en `MATRIZ.md`.
- `python reproducir.py`: mismo resultado que el publicado (27/12).
- 9 de la página y las del reproductor completo: bien el 26/12, en Chrome. Falta probar en más modelos de celular.

**No verificado después de sumar los flags (27/12)**
- `rastreo.py`, `completo.py`, `armar_completo.py` y `datos_volumen.py` con el video real: no está en la carpeta. Se probaron sus funciones con datos inventados y detectores de mentira. `ffprobe` no está instalado en esta compu y `completo.py` lo necesita. No se corrieron MediaPipe, `ffprobe`, el corte del video en partes ni `volumen.json` desde el audio real.
- `modelos.py` y el notebook en Colab. `tono_emocional` no tiene prueba propia: necesita el modelo real. El resto se probó con modelos de mentira.
- `web/qa_web.py` y `web/qa_completo.py` en Chrome: necesitan un video de prueba y Chrome en Linux. Sólo se probó su servidor y sus reemplazos.

**Pendiente**
- Permiso de Gelatina para mostrar la entrevista completa.
- Aplicar el mismo cálculo a otras entrevistas.
- Validar el modelo de voz en español rioplatense.
