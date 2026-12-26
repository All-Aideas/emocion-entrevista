# Método y límites

El objetivo es localizar pasajes de una entrevista para volver a escucharlos. El resultado es un índice descriptivo diseñado para este caso. No se dispone de etiquetas independientes de estado emocional, intención o veracidad que permitan validar esas interpretaciones.

## Material y alcance

El caso es la [entrevista de Gelatina](https://www.youtube.com/watch?v=lRtb_E_ve3k) del 23 de diciembre de 2026. El [notebook](emocion_entrevista.ipynb) toma audio y etiquetas de hablante de la [transcripción automática de Chequeado](https://chequeado.com/transcripcion-en-vivo/transcripcion/20261223-153634-cf8d). Whisper genera una transcripción adicional con marcas por palabra. Los textos de la interfaz son fragmentos automáticos y requieren cotejo con el video antes de citarlos.

La línea de tiempo cubre 8.455 segundos. La [bitácora de procesamiento](BITACORA.md) registra unos 471 segundos ausentes en la fuente de audio. Para alinear las frases con el video, se estima el desfase entre los dos relojes por fragmento, se suaviza con una mediana de siete fragmentos y se agregan 11,7 segundos. La misma corrección se aplica al inicio y al final de cada frase. Las marcas pueden desviarse varios segundos.

Los [16 capítulos](analisis/informe.py) conservan el orden del video y usan títulos abreviados. Las fronteras son decisiones de segmentación. El rótulo de un tramo no identifica la causa de lo que sucede dentro de él.

## Atribución de voces

1. Se agrupan las palabras por puntuación, pausas de más de 0,35 segundos y una duración objetivo máxima de seis segundos.
2. [SpeechBrain ECAPA](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb) genera una representación del timbre. Las referencias de una sola voz permiten estimar un centro por participante. Se asigna cada tramo al centro de mayor similitud.
3. La diferencia entre las dos similitudes se marca como dudosa por debajo de 0,05. Esos tramos siguen incluidos en las series disponibles. Las intervenciones breves, las interrupciones y la superposición pueden alterar la atribución.

El control interno alterna segmentos de referencia por persona entre dos grupos. Evalúa fragmentos de al menos un segundo con una sola voz etiquetada. Comparte la entrevista y la fuente de referencia con el análisis. Por eso sus resultados no cuantifican el error de toda la entrevista ni validan el índice. No se publica un porcentaje general de exactitud.

## Cinco señales y una referencia individual

| Señal | Cómo se obtiene | Peso relativo |
| --- | --- | ---: |
| Activación vocal estimada | Primera salida del [modelo de audEERING](https://huggingface.co/audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim) | 5 |
| Volumen | Nivel relativo de la señal a partir de su amplitud eficaz, en dB | 3 |
| Puntuación negativa del texto | Salida NEG de [RoBERTuito](https://huggingface.co/pysentimiento/robertuito-sentiment-analysis) sobre cada fragmento | 3 |
| Tono | Mediana de la frecuencia fundamental estimada entre 75 y 400 Hz | 2 |
| Valencia vocal invertida | Uno menos la tercera salida del modelo de audEERING | 2 |

Los pesos y umbrales son elecciones de diseño. Cuando se dispone de las cinco señales, los pesos de la tabla suman 15. El código conserva el nombre histórico `tension` para el índice y admite una entrada facial opcional. El notebook y la web usan una tabla facial vacía. La función experimental `analizar_rostros` de [modelos.py](analisis/modelos.py) queda fuera de este recorrido.

El [cálculo](analisis/nucleo.py) se repite por separado para cada persona.

1. Se asignan los rasgos de cada fragmento a sus segundos de inicio a fin, incluidos ambos extremos enteros. Si se superponen dos fragmentos de una misma voz, prevalece el último procesado.
2. A cada señal se le resta su mediana y se divide por 1,4826 veces la mediana de las desviaciones absolutas. Si la escala es insuficiente, se usa el desvío estándar y, si también es insuficiente, se asigna cero a los valores presentes. El resultado se limita al intervalo de −4 a 4.
3. Cada segundo combina las señales disponibles con sus pesos renormalizados. Una media móvil centrada de siete segundos produce la serie suavizada `s`. La ventana puede incluir observaciones posteriores y extender valores a huecos cercanos.
4. Se aplica `50 + 50 × tanh((s − mediana(s)) / 2)`. El centro se calcula antes de filtrar segundos sin cobertura. Para picos, promedios y curvas se conservan únicamente los segundos con señal observada.

El índice tiene una escala de 0 a 100. La referencia depende de la grabación completa de esa persona. Los números no son probabilidades. La compresión del audio, el micrófono, el vocabulario, la ironía y el desempeño de los modelos en español rioplatense pueden alterar los resultados. El experimento no permite separar estos efectos.

## Cómo se forman las vistas

| Vista | Unidad y criterio |
| --- | --- |
| Panel por segundo | Si hay dos voces, se conserva la de mayor volumen. El índice se redondea. Los segundos sin asignación aparecen con un guion. |
| Minutos | Media de los índices enteros del panel, con al menos tres segundos asignados. Se informa el número de segundos. La velocidad se muestra desde 15 segundos. |
| Curvas | Medias por persona en bloques de cinco segundos con cobertura, sin elegir entre voces superpuestas. |
| Capítulos | Media por persona de los segundos con cobertura, antes de redondear. Se omiten promedios con menos de 30 segundos. |
| Picos | Se eligen los seis valores más altos de cada voz con una separación mínima de 60 segundos entre ellos. La presentación es cronológica. |
| Preguntas | Turnos con signo de cierre de pregunta y al menos cuatro palabras. El fragmento visible puede estar recortado. Se exige un mínimo de ocho segundos de la otra voz tras el turno. |
| Acumulado | Se suma el exceso positivo del índice redondeado del panel sobre 60 y se divide por 60. El resultado en puntos·minuto depende del tiempo de intervención. |

En las preguntas, la media posterior empieza al final del turno y termina a los 90 segundos o en la siguiente pregunta detectada de la misma persona, lo que ocurra primero. La media previa usa los 60 segundos anteriores al inicio del turno y requiere al menos cinco segundos con datos. Una pregunta retórica, un cambio de tema o una interrupción pueden quedar incluidos.

En [hud.json](analisis/hud.json), 6.606 segundos se asignan a Milei, 1.008 a Rosemblat y 841 quedan sin asignar. Esos 841 incluyen silencios y otras ausencias de señal. No equivalen al audio faltante de la fuente. Las curvas y el panel pueden diferir porque tratan las superposiciones de modo distinto.

El [análisis de sensibilidad](analisis/datos_pagina.py) permite examinar siete configuraciones distintas de pesos con el archivo intermedio. Incluye la original, cinco omisiones individuales y pesos iguales. Excluir el texto equivale a usar solo la voz. Contarlo dos veces inflaría la cantidad de variantes. Estas comparaciones no sustituyen una validación externa.

## Seguimiento visual y privacidad

La versión pública reproduce YouTube y sincroniza el panel de voz con el reloj de la entrevista. Las barras muestran volumen relativo por segundo. Los primeros nueve segundos carecen de voz asignada. Las vistas de máscara y recortes solo se muestran al cargar el video procesado.

Para el seguimiento sincronizado, colocar una copia autorizada de la entrevista en `docs/entrevista.mp4`, con frecuencia constante, el montaje original y el mismo inicio. Usar Python 3.12 y ejecutar desde la raíz

```bash
python -m pip install -r web/requirements-rostros.txt
python web/procesar.py
```

MediaPipe calcula hasta dos caras a 12 muestras por segundo y conserva 468 puntos por cara en bloques de diez segundos en `docs/puntos/`. Se verifica la huella del video para reutilizar los datos. Al finalizar, `docs/vistas.js` activa las vistas sincronizadas. Los recortes se ordenan de izquierda a derecha sin asignar identidades. Los perfiles y cortes pueden causar errores. El índice de voz y texto se mantiene separado.

El MP4 y los bloques locales quedan fuera de Git. Mantener `docs/vistas.js` en false para una publicación que no incluya ambos. Para publicar el modo sincronizado se necesita permiso para alojar el video y espacio suficiente para el MP4 y los datos. Servir el MP4 con soporte de rangos y el JSON con compresión.

## Anexo de fuentes

Las [14 fichas](analisis/chequeo.json) son una selección editorial de intervenciones con referencias externas disponibles. Diez corresponden a Milei y cuatro a Rosemblat. No hubo muestreo representativo ni un relevamiento de todas las afirmaciones. Las fichas ofrecen contexto y no intervienen en el cálculo ni en las respuestas automáticas. Sus títulos resumen temas y no deben citarse como declaraciones literales.

Para proponer una corrección, indicá la marca temporal, el pasaje concreto, la fuente y la fecha de consulta. En las cifras importan el período, la población y la unidad. En asuntos judiciales hay que identificar qué actuación se describe. Una referencia puede quedar desactualizada.

<a id="reproduccion"></a>
## Reproducción

**Reconstruir la web** desde la raíz con Python 3.10 o posterior. Estos pasos usan los datos incluidos y la biblioteca estándar. No descargan modelos.

```bash
python analisis/chequeo.py
python web/construir.py
python web/construir.py --check
python web/vista.py
```

**Probar el cálculo y la interfaz** con FFmpeg en el PATH y Chrome instalado. Se usó Python 3.12. Las pruebas web simulan el reproductor y el asistente, comprueban varios anchos de pantalla y contemplan un fallo de carga de video.

```bash
python -m pip install numpy "pandas>=2.2" pytest playwright
python -m pytest -q analisis
python web/qa_web.py
```

La prueba de interfaz usa el modo de YouTube y simula el reproductor de YouTube.

**Recalcular desde el audio** es un proceso distinto. Usá una sesión nueva de Google Colab con GPU para ejecutar [el notebook](emocion_entrevista.ipynb). Descargá `resultado.json` desde los archivos de esa sesión y guardalo localmente en `analisis/`. Ese archivo contiene texto completo y está excluido de Git. Desde la raíz, ejecutá los siguientes pasos.

```bash
cd analisis
python informe.py
python datos_pagina.py
python datos_hud.py
cd ..
python web/construir.py
python web/vista.py
```

El notebook puede actualizarse con `python analisis/armar.py`. Los modelos, sus versiones y los servicios externos pueden cambiar. La reconstrucción de la web a partir de los JSON incluidos es verificable localmente. Una ejecución desde cero puede producir diferencias. Las pruebas de publicación también comprueban recuentos específicos de esta edición, por lo que un cambio de datos requiere revisarlos.
