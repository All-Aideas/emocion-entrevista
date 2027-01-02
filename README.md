# Emoción entrevista

## Modo prensa · Analizá tu propia fuente

Abrí **prensa.bat** en Windows o ejecutá `python iniciar.py` con el entorno preparado.
Elegí archivo, YouTube, pestaña o cámara. El navegador procesa la fuente junto con un servidor
local. Elegí el idioma para mejorar la transcripción y el análisis de palabras.
La pantalla está en español, inglés y portugués.

La vista protegida difumina toda la imagen y oculta las caras que encuentra. Para
marcar posibles menores, el equipo verifica TinyLens al iniciar. Si falta, el lanzador
de Windows intenta prepararlo. Si la pantalla dice **Modo parcial**, la estimación
de edad está pendiente. [Preparación y límites](PRENSA.md#verificar-edad).

**Para instalar con una IA**, dale el enlace de este repositorio y este pedido.

> Instalá y abrí Emoción entrevista en esta computadora. Seguí la sección de instalación de
> AGENTS.md o CLAUDE.md. Verificá primero el equipo y reutilizá lo que ya tengo. Probá el
> enlace local. Decime qué funciones están listas, qué falta y cómo volver a abrirlo.

[Guía para prensa, pruebas y límites](PRENSA.md) · [English quick start](PRENSA.md#english-quick-start)

La vista protege la imagen completa. Para publicar, revisá siempre el audio, los subtítulos y las
posibles identificaciones. La transcripción puede contener errores y nombres propios.

## Ensayo original · Milei y Rosemblat

Análisis con inteligencia artificial de la entrevista de Pedro Rosemblat a Javier Milei (Gelatina, 23 de diciembre de 2026). Muestra las 2 horas 20 minutos con el rastreo de los rostros encima y mide, segundo a segundo y para los dos, cuánto se apartan la voz y las palabras de lo habitual en cada uno.

**[Ver la página](https://claude.ai/artifact/XDWChVTjZFfzvu1VQ791gc)**

> **No detecta mentiras ni emociones internas.** «Tensión» es el nombre de un índice que resume señales de la voz y del texto. Alguien puede sonar tenso por entusiasmo, por el ruido o por el tema.

## Índice
- [Qué se ve en la página](#qué-se-ve-en-la-página)
- [Resultados](#resultados)
- [Cómo funciona](#cómo-funciona)
- [El índice de tensión](#el-índice-de-tensión)
- [Qué pasa si cambian los pesos](#qué-pasa-si-cambian-los-pesos)
- [Límites](#límites)
- [Reproducir el resultado](#reproducir-el-resultado)
- [Ver la página en tu computadora](#ver-la-página-en-tu-computadora)
- [Pruebas](#pruebas)
- [Archivos](#archivos)
- [Fuentes, modelos y licencias](#fuentes-modelos-y-licencias)

## Qué se ve en la página
- **La entrevista completa**, con el contorno de cada rostro y del cuerpo dibujado encima.
- **Una cara por persona**, con boca, ceño, cejas, sonrisa y labios.
- **La voz ahora:** un gráfico con el volumen real del sonido, medido 10 veces por segundo, y la altura, la activación y la carga negativa de la frase. La última barra, a la derecha, es lo que está sonando.
- **Atajos** a los momentos principales, y una línea de tiempo para ir a cualquier minuto.
- **Los picos** de cada uno, los momentos tranquilos y los cambios de tema que aflojaron la tensión.
- **Las preguntas** que más pesaron, de los dos lados.
- **Catorce datos chequeados** con sus fuentes: diez de Milei y cuatro de Rosemblat.
- **Un asistente** que responde solo con los datos de la página.

Atajos del teclado: espacio o K (pausa), flechas (5 segundos), M (sonido) y F (pantalla completa).

## Resultados
50 es lo habitual de cada persona. Cada uno se compara solo consigo mismo, así que un 60 de Milei y un 60 de Rosemblat no significan lo mismo.

| Tema | Milei | Rosemblat |
| --- | ---: | ---: |
| Lali | 63,6 | 60,5 |
| Economía y guerra | 60,2 | 55,9 |
| ANDIS y Karina Milei | 55,0 | 48,4 |
| Caso $Libra | 54,1 | 52,7 |
| Recesión | 53,0 | 50,7 |
| YPF | 53,0 | 50,5 |
| Jubilados | 51,6 | 49,3 |
| Amas de casa | 50,6 | 47,3 |
| Victoria Villarruel | 50,3 | 49,9 |
| Casta y Justicia | 49,5 | 47,6 |
| Patria | 49,3 | – |
| Malvinas | 45,0 | 48,6 |
| Estados Unidos | 42,7 | 47,5 |
| Elecciones 2027 | 36,2 | – |

Promedio mientras habla cada uno. El guion indica que habló menos de 30 segundos en ese tema.

- **Lali fue el tema con el índice más alto para los dos.** Ahí están también los dos picos más altos de Milei: 91 en 2:19:34 y 88 en 2:17:37.
- **El pico más alto de Rosemblat** fue 90, en 1:48:57, al hablar de la recesión.
- **Los dos aflojaron al pasar a Malvinas**, después del caso $Libra, y al pasar a amas de casa, después de economía y guerra.
- **Milei sonrió más en Patria y fútbol:** 33% del tiempo, contra 15% en toda la entrevista. Rosemblat, 1%. Se mide solo en primeros planos.

## Cómo funciona

```mermaid
flowchart LR
  A[Audio público] --> B[Whisper: texto y tiempos]
  A --> C[ECAPA: quién habla]
  A --> D[Praat: volumen y altura]
  A --> E[wav2vec2: activación y valencia]
  B --> F[RoBERTuito: carga negativa]
  C --> G[Índice por persona y por segundo]
  D --> G
  E --> G
  F --> G
  G --> H[Página]
  V[Video] --> M[MediaPipe: rostro y cuerpo]
  M --> H
```

1. **Texto.** Whisper turbo transcribe el audio, con el tiempo de cada palabra.
2. **Quién habla.** ECAPA (SpeechBrain) arma una huella de cada voz a partir de los hablantes que marca Chequeado. En tramos de control con un solo hablante acertó el 99,9% con Milei y el 100% con Rosemblat.
3. **Cómo suena.** Praat mide volumen y altura. Un wav2vec2 de audEERING estima la activación (cuánta energía tiene la voz) y la valencia (si suena más o menos agradable).
4. **Qué dice.** RoBERTuito, entrenado en español, estima la carga negativa de cada frase.
5. **Tiempos.** Al audio público le faltan tramos. Cada frase se ubicó comparándola con el sonido original de la entrevista (`analisis/alineacion.json`).
6. **Rostro.** MediaPipe sigue 478 puntos por cara y 33 del cuerpo. **No entra en el índice:** es una capa visual con sus propias medidas.

No hay reconocimiento facial. Quién es quién sale de dónde está sentado cada uno en el plano general y de la ropa en los primeros planos.

## El índice de tensión
Para cada persona y cada señal se calcula cuánto se aparta de su propia mediana, en desvíos. Después se combinan con estos pesos:

| Señal | Peso |
| --- | ---: |
| Activación de la voz | 33% |
| Volumen | 20% |
| Carga negativa del texto | 20% |
| Altura de la voz | 13% |
| Valencia negativa de la voz | 13% |

El resultado se suaviza en 7 segundos y se lleva a una escala de 0 a 100: **50 es lo habitual y 88 equivale a unos dos desvíos por encima**. Los porcentajes están redondeados.

**Los pesos los elegimos nosotros. No salen de una validación científica.** Por eso probamos qué pasa al cambiarlos. El cálculo está en `serie_tension`, en `analisis/nucleo.py`.

## Qué pasa si cambian los pesos
`python analisis/sensibilidad.py` repite todo con otros pesos (unos 4 minutos).

| Prueba | Tema con el índice más alto | Picos de Milei que se mantienen | Picos de Rosemblat que se mantienen |
| --- | --- | ---: | ---: |
| 200 combinaciones al azar, cada peso movido hasta un 50% | Lali, siempre y para los dos | 5,5 de 7 en promedio | 6,6 de 7 en promedio |
| Todas las señales pesan igual | Lali | 5 de 7 | 7 de 7 |
| Sin volumen | Economía y guerra (Lali, segundo) | 4 de 7 | 6 de 7 |
| Sin altura | Lali | 5 de 7 | 6 de 7 |
| Sin activación | Lali | 4 de 7 | 4 de 7 |
| Sin valencia | Lali | 5 de 7 | 6 de 7 |
| Sin carga del texto | Lali | 3 de 7 | 6 de 7 |
| Sin el modelo de voz entrenado en inglés | Lali | 3 de 7 | 4 de 7 |

**Qué tan firme es cada cosa:** el orden de los temas aguanta bien. Los picos puntuales dependen más de cómo se calcula, así que conviene no sacar conclusiones de un minuto suelto.

## Límites
- **Es una sola entrevista.** No alcanza para generalizar ni para comparar a uno con el otro.
- **El modelo de activación y valencia se entrenó con habla en inglés** y no lo validamos en español rioplatense. Aporta el 47% del índice.
- **La activación no distingue enojo de entusiasmo.** Hablando de Palermo, Milei sonrió y su índice marcó 49, casi lo habitual.
- **Milei habló unas seis veces más que Rosemblat** (94 minutos contra 15), así que hay menos datos del segundo.
- **Faltan unos 8 minutos** que no están en el audio público.
- **Cuando se pisan**, alguna frase puede quedar asignada al otro.
- **La transcripción es automática** y puede tener errores.
- **El rastreo se pierde por momentos**, unos segundos, cuando la cara queda tapada o muy de perfil. No mide pulso, pupilas ni sudor.

## Reproducir el resultado
Hace falta Python 3.11 o más nuevo.

```
git clone https://github.com/All-Aideas/emocion-entrevista
cd emocion-entrevista
pip install -r requirements.txt
python reproducir.py
```

Recalcula el índice, los promedios, los picos y la página a partir de `analisis/medidas.json`, y los compara con lo publicado. Tarda menos de un minuto, no necesita GPU y tiene que terminar en **«Mismo resultado que el publicado»**.

**Desde el audio, con GPU gratuita:**

1. Abrí [Google Colab](https://colab.research.google.com) y subí `emocion_entrevista.ipynb` (Archivo → Subir notebook).
2. Elegí Entorno de ejecución → Cambiar tipo → GPU T4, y después Ejecutar todo. Baja solo el audio que publica Chequeado.
3. Al final se descarga `resultado.json`. En la carpeta del proyecto: `python reproducir.py ruta/a/resultado.json`

El comando dice cuánto se diferencia tu corrida de la publicada. En la nuestra, de cero y en otra máquina, coincidieron los 12 picos. Con otras versiones de los modelos puede variar apenas.

## Ver la página en tu computadora
En Windows, doble clic en `abrir.bat`. En Mac o Linux:

```
cd docs
python3 -m http.server 8765
```

Abrí http://localhost:8765 en Chrome. Abrir `index.html` directo, sin servidor, no funciona.

**Sin el video** se ve YouTube con los datos sincronizados. Con **Ver con rastreo**, Chrome te pide compartir esa pestaña y el rastreo se hace en vivo en tu equipo: no se graba ni se envía nada.

**Con tu copia del video** se ve igual que la página publicada, con la entrevista completa y el rastreo encima. Necesitás [ffmpeg](https://ffmpeg.org/download.html):

```
pip install -r requirements-rastreo.txt
python analisis/completo.py ruta/al/video.mp4
```

Rastrea las 2 horas 20 minutos (unos 25 minutos en una computadora de dos núcleos), corta el video en 145 partes y deja todo en `docs/completo/`. Si se interrumpe, el mismo comando sigue desde donde quedó. Está pensado para el video de esta entrevista: la duración y cómo se distingue a cada uno están fijos en el código.

## Pruebas

| Qué prueba | Comando |
| --- | --- |
| Todo el código, con datos chicos (necesita ffmpeg y Node). También avisa qué funciones no ejecuta ninguna prueba | `node scripts/qa.js` |
| Cálculo, 23 pruebas (necesita ffmpeg) | `cd analisis && python -m pytest test_nucleo.py` |
| Que el resultado sea el publicado | `python reproducir.py` |
| La página: pantallas, rastreo en vivo, celular y asistente | `python web/qa_web.py` |
| El reproductor con la entrevista completa | `python web/qa_completo.py` |

Las dos últimas usan Playwright y Chrome. Al principio de cada archivo está lo que necesitan.

## Archivos

| Ruta | Qué es |
| --- | --- |
| `emocion_entrevista.ipynb` | Notebook de Colab: del audio a las medidas. Se arma con `analisis/armar.py`. |
| `analisis/nucleo.py` | El cálculo: índice, picos, preguntas y tiempos. |
| `analisis/modelos.py` | Los modelos de voz y texto. |
| `analisis/medidas.json` | Las medidas de cada frase, sin el texto. |
| `analisis/sensibilidad.py` | La prueba de pesos. |
| `analisis/completo.py` | Rastreo de la entrevista entera. Usa `rastreo.py` y `armar_completo.py`. |
| `analisis/datos_*.py`, `chequeo.py` | Generan los datos que muestra la página. |
| `tests/`, `MATRIZ.md` | Una prueba por función y el resumen de riesgo. |
| `docs/` | La página lista para abrir, con los modelos de MediaPipe. |
| `web/plantilla.html` | La página para editar. Después, `python web/armar_web.py` rearma `docs/index.html`. |
| `STATUS.md`, `MEMORY.md`, `BITACORA.md` | Estado, criterios e historia del proyecto. |

El video, el audio y la transcripción completa **no se incluyen**.

## Fuentes, modelos y licencias
- **Entrevista:** [Gelatina](https://www.youtube.com/watch?v=lRtb_E_ve3k), 23 de diciembre de 2026. Los derechos son de sus autores.
- **Audio y hablantes de referencia:** [transcripción pública de Chequeado](https://chequeado.com/transcripcion-en-vivo/transcripcion/20261223-153634-cf8d).
- **Modelos:** [Whisper](https://github.com/openai/whisper), [ECAPA de SpeechBrain](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb), [wav2vec2 de audEERING](https://huggingface.co/audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim), [RoBERTuito](https://huggingface.co/pysentimiento/robertuito-sentiment-analysis) y [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/guide). Cada uno tiene su licencia. **El de audEERING es solo para investigación y uso no comercial** (CC BY-NC-SA 4.0).
- **Este código:** [licencia MIT](LICENSE). Podés usarlo, modificarlo y distribuirlo, también con fines comerciales, si conservás el aviso de autoría. No cubre la entrevista ni los modelos: los archivos de MediaPipe en `docs/` son Apache 2.0, y el modelo de voz de audEERING no permite uso comercial.

Proyecto de César Riat, [All Aideas](https://github.com/All-Aideas). Hecho con ayuda de IA.
