# Bitácora técnica

## 26 de diciembre de 2026

### Procesamiento del audio

- Se usó el audio de referencia de Chequeado y se estimó una diferencia acumulada de 471 segundos respecto del video. El ajuste inicial de 11,7 segundos se obtuvo contrastando tres frases. La incertidumbre observada fue de aproximadamente dos segundos en esos puntos.
- Se adoptó Whisper para la transcripción y se contrastó la atribución de voces en fragmentos de un único hablante de la misma grabación. La superposición sigue siendo una fuente de error. Un ejemplo para revisión manual se ubica alrededor de 2:15:07.
- Se reemplazó la escala de percentiles por una transformación centrada y robusta. Se restringió la selección de picos a segundos con señal observada.

### Corrección del reloj

Una versión inicial de `a_reloj_video` utilizaba la hora de inicio ya convertida para corregir el final de cada frase. El error llegó a desplazar finales hasta 111 segundos y afectaba series, picos, medias y ventanas de preguntas. Esas versiones previas no son aptas para interpretar resultados.

Se pasó a usar la misma corrección para los dos extremos y se incorporó una mediana móvil para reducir fluctuaciones. Las pruebas comprueban la duración de las frases y la conservación de saltos de reloj. Se sincronizó el código embebido en el notebook con la versión corregida.

### Presentación y revisión

- La vista inicial muestra el principio del video. Los capítulos, picos y turnos interrogativos se recorren en orden temporal.
- El panel por segundo deja vacíos los valores sin voz asignada. El acumulado se obtiene de los segundos asignados, en lugar de atribuir cinco segundos completos a cada bloque con datos parciales.
- Se separaron las referencias documentales del índice y del asistente. Se retiraron las etiquetas de veredicto.
- Se consolidaron dos variantes de pesos equivalentes. Se añadió una prueba de invariancia ante el intercambio de nombres y otra para la entrada facial vacía.
- Se separaron la generación de la web, las pruebas de interfaz y la prueba optativa con captura. Los datos de voz y texto de esta edición se conservaron.

[Volver al método](METODOLOGIA.md)
