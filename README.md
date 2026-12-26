# Voz y texto en una entrevista

¿Cómo varían el volumen, el tono y el lenguaje de una persona a lo largo de una conversación? Este proyecto permite recorrer la entrevista de Pedro Rosemblat a Javier Milei en Gelatina, del 23 de diciembre de 2026, y volver al video para escuchar cada tramo en contexto.

[Video original](https://www.youtube.com/watch?v=lRtb_E_ve3k) · [Transcripción de referencia](https://chequeado.com/transcripcion-en-vivo/transcripcion/20261223-153634-cf8d) · [Método y límites](METODOLOGIA.md) · [Notebook](emocion_entrevista.ipynb)

![Índice medio por minuto. Dos series con referencia individual en 50 y huecos donde faltan datos.](web/recorrido.svg)

**Cada persona se compara con su propia serie en esta entrevista.** El índice combina cinco señales de voz y texto. El 50 marca la mediana de la serie suavizada. Un valor alto no demuestra nerviosismo, enojo, falta de sinceridad ni el efecto de una pregunta.

## Por qué importa la duración

Los dos máximos por minuto ilustran un límite del promedio. En ambos casos, la estimación se apoya en pocos segundos.

| Voz | Inicio del minuto | Índice medio | Segundos asignados en ese minuto |
| --- | --- | ---: | ---: |
| Javier Milei | [0:51:00](https://www.youtube.com/watch?v=lRtb_E_ve3k&t=3060s) | 84 | 5 de 60 |
| Pedro Rosemblat | [1:49:00](https://www.youtube.com/watch?v=lRtb_E_ve3k&t=6540s) | 90 | 6 de 60 |

La tabla usa el [panel por segundo](analisis/hud.json), que conserva una sola voz cuando hay superposición. El gráfico incluye minutos con al menos tres segundos asignados. Para interpretar un pico, conviene escuchar el intercambio completo y comprobar quién habla.

## Explorar en tu equipo

En Windows, con Python instalado, abrí [abrir.bat](abrir.bat). También podés ejecutar este comando desde la raíz del repositorio y entrar en [localhost:8765](http://localhost:8765/).

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory docs
```

La [web publicada](https://voz-y-texto-entrevista.velvetpepper32.chatgpt.site) tiene tres vistas. En la versión con YouTube, la malla y los recortes se muestran sobre la portada estática. La voz y el texto siguen el tiempo del video. Para sincronizar las tres vistas con una copia autorizada, consultá el [procesamiento único](METODOLOGIA.md#seguimiento-visual-y-privacidad).

## Qué se puede revisar

- **16 capítulos** en orden cronológico, con las mismas reglas para ambos participantes.
- **12 picos y 99 turnos con posibles preguntas** en los [datos de la página](analisis/datos.json). La puntuación, el texto y la asignación de voces pueden contener errores.
- **14 referencias de contexto** en un [anexo editorial](analisis/chequeo.json). La selección es parcial y queda separada del índice.
- **Código y pruebas** para [reconstruir la página y revisar el cálculo](METODOLOGIA.md#reproduccion).

Faltan unos 471 segundos del audio de referencia. El proyecto estudia una entrevista y no permite generalizar a otras conversaciones ni evaluar posiciones políticas.

## Correcciones

Si encontrás un error, [abrí una incidencia](https://github.com/All-Aideas/emocion-entrevista/issues/new) con el minuto del video, el dato que observaste, la corrección propuesta y una fuente. Para cambios metodológicos, incluí un caso reproducible que permita revisar el efecto en ambas series.
