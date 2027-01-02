# Modo prensa

Para revisar conferencias, entrevistas, declaraciones deportivas, anuncios y transmisiones.
El resultado ayuda a localizar una cita y escuchar qué cambió. La interpretación y la
atribución son decisiones editoriales.

## Usarlo

1. Con el entorno ya preparado, abrí `prensa.bat` o ejecutá `python iniciar.py`.
   Mantené abierta la terminal. El enlace de cada sesión se limita a 127.0.0.1.
2. En **Mi equipo** revisá qué funciones están disponibles. Para subtítulos más rápidos,
   elegí el idioma cuando lo conozcas. El glosario admite hasta 240 caracteres y puede
   ayudar con nombres propios. Una sugerencia equivocada también puede sesgar el texto.
3. En **Archivo** elegí un video o audio que el navegador pueda reproducir.
   Para **YouTube**, pegá el enlace, tocá **Abrir**, volvé al panel y elegí
   **Compartir pestaña y analizar**. Indicá la pestaña correcta y activá el audio.
   Si la fuente ya está abierta, usá **Pestaña** directamente. **Cámara** pide permiso
   para imagen y micrófono. El navegador controla la autorización y qué audio permite capturar.
4. Empezá el análisis. Se mide cada segundo. Los subtítulos llegan por bloques de hasta doce
   segundos, cortados en una pausa, más el tiempo que tarda el modelo. Desactivá los subtítulos en equipos lentos.
   Si grabás una vista protegida, elegí un segmento corto por el consumo de memoria.
5. Al finalizar, buscá palabras y tocá un tiempo para revisar el archivo. Otro toque en
   el mismo tiempo pausa la reproducción. Las transmisiones comparten el reloj de captura,
   no el reloj original de la emisión. No se guarda una copia rebobinable del vivo.
6. Descargá resultados antes de iniciar otra sesión o cerrar. Detené el servidor con Ctrl+C.

## Qué recibe la redacción

| Salida | Uso | Precaución |
|---|---|---|
| JSON | Frases, tiempos, términos, gestos disponibles, pistas visuales temporales, modelos y revisiones, versiones, faltantes y configuración | Puede incluir el glosario y nombres propios. Guardalo como material de trabajo. |
| CSV | RMS en dBFS, F0 en Hz y cantidad de marcos periódicos por segundo | Cada fila corresponde a la mezcla de audio. |
| SRT | Subtítulos con tiempos para revisar en un editor | Comprobá nombres, cifras y cortes contra la fuente. |
| WebM opcional | Vista difuminada sin pista de audio ni subtítulos incrustados | Revisá cuadro por cuadro antes de difundir. No cambia la transmisión original. |

## Instalar desde cero

Una IA con acceso a la computadora puede seguir [AGENTS.md](AGENTS.md).
Con Python 3.12 de 64 bits, desde la carpeta del proyecto en Windows PowerShell:

```powershell
python iniciar.py --check
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-prensa.txt
.\.venv\Scripts\python.exe iniciar.py --preparar
.\.venv\Scripts\python.exe iniciar.py --check
.\.venv\Scripts\python.exe iniciar.py
```

En Linux o macOS, usá `python3` y `.venv/bin/python`. Si el chequeo del entorno existente
ya da `listo`, se pueden omitir la creación y la instalación. No se necesita firmar
un binario propio. El navegador recomendado es Chrome o Edge de escritorio actualizado.
Los avisos de 4 procesadores lógicos, 8 GB de RAM, 2 GB disponibles y 3 GB de disco libre
son orientativos para el perfil base. Un modelo más grande puede necesitar bastante más.

**Vivos.** El modelo medium tardó 12 s por bloque de unos 11 s en un equipo de 16 procesadores
lógicos, con el idioma elegido, y más en automático. En una transmisión larga se atrasa.
Antes de cubrir un vivo sumá el modelo liviano con `python iniciar.py --rapido`, unos 490 MB,
y reiniciá. Queda primero en la búsqueda. Todavía falta medirlo en este equipo.

**Descargas.** El chequeo no descarga nada. Con `--preparar` se busca primero una copia
de Whisper multilingüe en la caché local de Hugging Face. Se prefiere small, luego base,
medium y tiny. Si falta, se pide small. También se solicita el estimador de edad.
La medición acústica y el detector de caras frontal funcionan sin esas descargas.
El material no se envía a servicios de inferencia. YouTube y las instalaciones sí
necesitan sus propias conexiones. En una carpeta sincronizada, como OneDrive, elegí
con cuidado dónde guardar las descargas de resultados.

**Extensiones.** Para sumar postura y gestos, instalá `requirements-rastreo.txt` en el
entorno virtual. Para la polaridad neuronal, instalá `requirements-texto.txt` junto a
`requirements-prensa.txt` y ejecutá `python iniciar.py --texto` con ese intérprete.
Reiniciá el servidor para tomar las nuevas descargas. Los modelos conservan sus licencias.

## Cómo interpretar y repetir la medición

- Se promedian los canales y se remuestrea a 16 kHz. Cada bloque de hasta un segundo
  se centra y se mide por RMS relativo a escala digital completa. El piso numérico
  es −120 dBFS. Es una lectura de la grabación, no de la presión sonora física en la sala.
- En ventanas de 50 ms con salto de 25 ms se estima la frecuencia fundamental por
  autocorrelación normalizada en torno a 70–400 Hz. Se descartan ventanas por debajo de
  −55 dBFS o sin un pico de al menos 0,65. Se informa la mediana con tres o más ventanas.
  El ruido periódico y la música pueden producir detecciones. Voces fuera del intervalo pueden fallar.
- Se compara la señal periódica con la mediana de los 30 segundos previos, exigiendo
  al menos cinco observaciones. Se muestran hasta ocho subidas de 6 dB o más, o de
  3 dB con al menos 30 % de aumento de F0. Se separan eventos por cuatro segundos.
  Son umbrales exploratorios. Una voz alta por sí sola no prueba que alguien gritara.
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) corre en CPU int8 con
  VAD y un candidato por bloque. En automático, el idioma se detecta por bloque.
  Se filtran términos por idioma y se cuentan palabras, pares contiguos, expresiones
  de relleno y repeticiones textuales. Una expresión frecuente puede ser deliberada.
  Los recuentos no equivalen a tiempo hablado por tema. Se omiten palabras que el ASR no transcribe.
- Español, inglés, portugués, francés, alemán e italiano cuentan con perfiles propios.
  Los demás idiomas reconocidos en automático usan conteos básicos sin polaridad.
  El léxico básico tiene cobertura limitada. Reconoce contracciones y elisiones, como
  «isn't», «l'eau» o «dell'acqua», y no toma un saludo como opinión. En chino, japonés,
  tailandés y otras lenguas sin espacios no se cuentan palabras.
- El ritmo es la cantidad de palabras por minuto de cada frase de 2,5 segundos o más y al
  menos cinco palabras. Se compara con la mediana de la grabación en el mismo idioma, desde
  cuatro frases, y se marca una diferencia de 30 % o más. Mezcla hablantes y depende de los
  tiempos que estima Whisper. No compares idiomas entre sí: el alemán une palabras.
- [XLM-T](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment)
  es opcional, fue ajustado en publicaciones de redes y requiere validación periodística.
- Para evitar exponer caras, la vista se genera desde una miniatura de 16 × 9 píxeles
  con desenfoque. Se superponen máscaras opacas. Se intenta muestrear dos cuadros por
  segundo. La cascada frontal de scikit-image puede perder perfiles y caras pequeñas.
  MediaPipe agrega postura y coeficientes de apertura de boca y sonrisa, sin atribuir
  emoción. Los números se enlazan por cercanía. Pueden cambiar o intercambiarse en un corte.
- [TinyLens](https://huggingface.co/tinylens/age-classifier-small) es necesario para los avisos de posible minoría.
  Se usa un recorte por detección y nueve grupos de edad aparente. Con confianza máxima
  menor a 0,5 se marca incertidumbre, salvo que los grupos de 0 a 19 sumen la mitad o más.
  En ese caso se marca posible minoría. Con masa de al menos 0,15 en los grupos de
  0 a 19 se marca posible minoría. Si la masa en 30 o más es menor que 0,85 también
  se marca incertidumbre. Son criterios de revisión, sin calibración local. Todas las
  caras permanecen ocultas. Una estimación no establece la edad de nadie.
- La vista no oculta lo que revele el contexto, la voz o el texto. No distribuir
  originales ni resultados privados. El registro técnico contiene nombres de operaciones.
- Para replicar, conservá en privado la misma fuente, el tramo exacto, la rama y commit,
  el JSON y las versiones de navegador e intérprete. Usá el mismo idioma y glosario.
  En vivo, la compresión y el reloj pueden variar. En archivos, el modelo se pone al día
  pausando la reproducción si se acumulan bloques. Un equipo lento puede perder bloques
  en directo. Revisá `faltantes` y comprobá el arranque y el final de la grabación.

## Pruebas de aceptación

Instalá también `requirements.txt` para el QA histórico. En el entorno preparado:

```text
node scripts/qa.js
python reproducir.py
python scripts/probar_prensa.py
```

El tercer comando usa Playwright para Python y Chrome. Genera en `qa/` un WAV de
180 Hz con una subida de unos 17 dB en el segundo 6. Comprueba la página de escritorio
y el ancho móvil, pausa, descarga, señal, cámara de prueba y captura de pestaña.
Con `--clip ruta.mp4` usa en cambio un video de control en inglés que contenga
«water quality». Necesita Whisper y comprueba SRT y WebM, incluida la ausencia de
audio si encuentra FFmpeg. No lo ejecutes con material privado.

## Verificar edad

Ejecutá `python iniciar.py --preparar-edad` y después `python iniciar.py --check`.
Para dar por lista la estimación se exige una huella válida, una inferencia real de control
y el campo `edad` con el modelo y la revisión. El chequeo devuelve 0 si está listo,
2 si faltan requisitos de ejecución y 3 si puede abrir en modo parcial sin estimación.
Los subtítulos y otros modelos tienen su propio estado. El lanzador de Windows intenta
preparar el modelo de edad cuando recibe 3. El chequeo solo nunca descarga nada.

Si la consola no se conecta, descargá [el archivo ONNX de la revisión verificada](https://huggingface.co/tinylens/age-classifier-small/blob/38c205158782aedb60f43fe3c914c914e1541707/onnx/model.onnx)
con el navegador. Guardalo en `modelos/edad/onnx/model.onnx` dentro del proyecto.
La huella SHA-256 debe ser `b95a484ce6cc54408671c9de8d2ee2ea238032a238fc1da22b1001b535fec559`.
Reiniciá el servidor y comprobá **Mi equipo**. Los pesos quedan fuera de Git.
El intervalo 10 a 19 años incluye edades a ambos lados de los 18. El aviso
sirve para revisar el fragmento. Nunca habilita a mostrar el rostro.

## English quick start

Ask your local coding assistant to follow the installation steps in AGENTS.md.
Run `python iniciar.py --check` and then `python iniciar.py` in the prepared environment.
Exit code 3 means age warnings are unavailable. Run `python iniciar.py --preparar-edad`,
repeat the check and restart the server. The image remains blurred in limited mode.
The interface follows your browser language and can be switched between English, Spanish
and Portuguese at the top. Select **File** for a local recording, **Tab** for a browser tab
with audio, or **Camera** for a webcam and microphone. For YouTube, open the link and share
the correct tab with audio enabled. Choose the **Audio language** and click
**Start analysis**. Click **Finish** to end. For live sources add the lighter subtitle
model first with `python iniciar.py --rapido`, about 490 MB. Terminal messages are in Spanish.

Use the time links to review changes in pitch and volume against the original recording.
Export JSON, CSV, SRT or a silent blurred WebM. The timeline describes the mixed signal.
Verify quotes, speaker attribution and privacy before publishing. The prototype
cannot establish a speaker's mental state, identity, age or truthfulness.
