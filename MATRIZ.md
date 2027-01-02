# MATRIZ DE PRUEBAS Y RIESGO

_La arma `node scripts/qa.js` a partir de las pruebas. No se edita a mano._

## Pruebas

| Función | Qué se comprueba | Código | Prueba | Casos | Estado |
|---|---|---|---|---|---|
| Armar la línea de audio | Cada fragmento queda en su segundo exacto y se informa cuánto audio falta | analisis/nucleo.py | `tests/test_linea_audio.py` | 4 | ✓ pasa |
| Chequeo de datos | Cada dato chequeado tiene persona, momento, veredicto conocido y fuente, y el archivo publicado está al día | analisis/chequeo.py | `tests/test_chequeo.py` | 2 | ✓ pasa |
| Cierre de la iteración | Bloquea código huérfano, sin señales, pruebas perdidas y registros incompletos o repetidos | scripts/qa.js | `tests/cierre.test.js` | 7 | ✓ pasa |
| Contracciones, elisiones y otros alfabetos | Una negación contraída invierte la polaridad, los artículos pegados no cuentan como tema y un idioma sin espacios no se cuenta mal | prensa/idioma.py | `tests/test_prensa_idiomas_reales.py` | 27 | ✓ pasa |
| Cortar en trozos | Corta en pausas, en el fin de una oración y a los 6 segundos, sin perder palabras | analisis/nucleo.py | `tests/test_trozos.py` | 2 | ✓ pasa |
| Datos de la página | Arma picos, preguntas, series y promedios por tema, y deja los pesos como estaban | analisis/datos_pagina.py | `tests/test_datos_pagina.py` | 2 | ✓ pasa |
| Datos por segundo y por minuto | Un dato por cada segundo de la entrevista, entre 0 y 99, y vacío donde nadie habla | analisis/datos_hud.py | `tests/test_hud.py` | 2 | ✓ pasa |
| Detectar rostros y advertir posible minoría | Detecta en una foto de prueba, rechaza datos inválidos y protege ante duda, falla o modelo ausente | prensa/caras.py | `tests/test_prensa_caras.py` | 7 | ✓ pasa |
| Diagnóstico e instalación para prensa | Diagnóstico sin red, indica módulos y recursos faltantes, comprueba versiones y no publica datos de usuario | iniciar.py, prensa/equipo.py, requirements-prensa.txt | `tests/test_prensa_equipo.py` | 10 | ✓ pasa |
| Encontrar ffmpeg | Lo encuentra en el PATH o en la carpeta bin del usuario; si no está, dice qué falta y dónde ponerlo | analisis/nucleo.py | `tests/test_programas.py` | 3 | ✓ pasa |
| Encontrar picos | Los picos salen sólo donde la persona habla, separados y de mayor a menor | analisis/nucleo.py | `tests/test_picos.py` | 3 | ✓ pasa |
| Entrevista completa | Con datos inventados: lee cuadros, corta en partes de alrededor de un minuto, une huecos cortos y comprime sin perder puntos. Falta probarlo con el video | analisis/completo.py, analisis/armar_completo.py | `tests/test_entrevista_completa.py` | 8 | ✓ pasa |
| Flags de Python | Cada paso dice cuando empieza, cuando termina bien y donde se rompe, sin tapar el error | analisis/nucleo.py, analisis/test_nucleo.py | `tests/test_flags_python.py` | 2 | ✓ pasa |
| Índice de tensión | 50 es lo habitual de cada persona, un momento fuerte sube y el ruido no parece tensión | analisis/nucleo.py | `tests/test_tension.py` | 8 | ✓ pasa |
| Informe de prensa y captura | Solo admite enlaces de YouTube válidos, SRT limpio, picos relativos, identidades temporales y exportación auditable | prensa/publico/informe.js, prensa/publico/estudio.js, prensa/publico/audio.js | `tests/prensa.test.js` | 6 | ✓ pasa |
| Informe por tema | Cada segundo cae en su tema, usa la transcripción si está y si no los números, y muestra el resumen | analisis/informe.py | `tests/test_informe.py` | 4 | ✓ pasa |
| Medir la precisión de la transcripción | Cuenta palabras cambiadas, omitidas y agregadas contra un texto escrito a mano, sin castigar mayúsculas ni puntuación | scripts/precision.py | `tests/test_precision.py` | 4 | ✓ pasa |
| Medir preguntas | Cada pregunta queda con la tensión del que responde, hasta la pregunta siguiente; sin respuesta no se cuenta | analisis/nucleo.py | `tests/test_preguntas.py` | 4 | ✓ pasa |
| Medir voz y texto con modelos | Con modelos de mentira: no pierde palabras, elige la carga negativa y mide volumen y tono. Los modelos reales sólo corren en Colab | analisis/modelos.py | `tests/test_modelos.py` | 4 | ✓ pasa |
| Notebook de Colab | El notebook publicado lleva el mismo código que analisis/, y sus celdas traen el audio, miden y exportan | analisis/armar.py, analisis/celda_audio.py, analisis/celda_analisis.py, analisis/celda_salida.py | `tests/test_notebook.py` | 7 | ✓ pasa |
| Página web | La página publicada es exactamente la que sale de la plantilla y los datos, sin huecos sin llenar | web/armar_web.py, web/plantilla.html, docs/index.html | `tests/test_pagina.py` | 3 | ✓ pasa |
| Pantalla y controles de prensa | Controles legibles sin superposición, tres anchos, error sin archivo, pausa, fuentes y exportación reales en Chrome | prensa/publico/index.html, prensa/publico/prensa.css, prensa/publico/estudio.js, scripts/probar_prensa.py | `tests/test_prensa_pantalla.py` | 10 | ✓ pasa |
| Pasar al reloj del video | Los tiempos del audio pasan al reloj del video sin cambiar cuánto dura cada frase | analisis/nucleo.py | `tests/test_reloj.py` | 4 | ✓ pasa |
| Poner nombre a las voces | El que más pregunta es el entrevistador; con una sola voz avisa | analisis/nucleo.py | `tests/test_asignar_voces.py` | 2 | ✓ pasa |
| Rastreo de caras y cuerpos | Con detectores de mentira: ubica las cabezas, distingue por lugar o ropa y no duplica. Falta probarlo con MediaPipe y el video | analisis/rastreo.py | `tests/test_rastreo.py` | 5 | ✓ pasa |
| Reconocer cada voz por ejemplos | Acierta más del 95% aunque uno hable mucho más y haya etiquetas malas | analisis/nucleo.py | `tests/test_voces_por_ejemplo.py` | 2 | ✓ pasa |
| Registro local sin datos | Marca éxito y rotura sin escribir contenido, rutas del usuario ni mensajes de excepción | prensa/flags.py | `tests/test_prensa_flags.py` | 5 | ✓ pasa |
| Remuestreo de audio en segundo plano | Promedia canales, vacía el último bloque y marca una entrada inválida sin filtrar muestras | prensa/publico/audio.js | `tests/audio.test.js` | 3 | ✓ pasa |
| Reproducir el resultado | Dice qué coincide con lo publicado y frena si algo cambió o un guion se rompe. La corrida entera es python reproducir.py | reproducir.py | `tests/test_reproducir.py` | 4 | ✓ pasa |
| Ritmo y cortes de bloque | El ritmo se compara con la mediana del mismo idioma y el audio se corta en la pausa, sin perder ni repetir muestras | prensa/publico/informe.js | `tests/ritmo.test.js` | 4 | ✓ pasa |
| Servidor local aislado | Solo sirve recursos previstos por loopback, valida origen, formato y longitud y no expone archivos | prensa/servidor.py | `tests/test_prensa_servidor.py` | 4 | ✓ pasa |
| Sincronizar una rama de revisión | Solo cambia el clon limpio a la revisión exacta con un padre correcto. Frenar por conflicto, rama ocupada u origen distinto | scripts/sincronizar.py | `tests/test_sincronizar.py` | 13 | ✓ pasa |
| Textos de la pantalla en tres idiomas | Español, inglés y portugués tienen las mismas claves y variables, nada queda vacío y todo lo que usa la página existe | prensa/publico/textos.js, prensa/publico/index.html, prensa/publico/estudio.js | `tests/textos.test.js` | 4 | ✓ pasa |
| Transcribir por idioma con glosario y reloj | Respeta idioma, auto y glosario, conserva los tiempos y evita inventar texto en silencio | prensa/idioma.py | `tests/test_prensa_idioma.py` | 9 | ✓ pasa |
| Voz directa por segundo | Frecuencia y RMS conocidos, ruido sin tono, silencio sin falsos picos y entrada inválida | prensa/voz.py | `tests/test_prensa_voz.py` | 10 | ✓ pasa |
| Comparar voces con Chequeado | El acierto se pesa por palabras y no cuenta ventanas con dos personas ni voces dudosas | analisis/nucleo.py | `tests/test_comparar_voces.py` | 2 | ✓ pasa |
| Exportar el resultado | Guarda todas las tablas en un archivo con el aviso de que no detecta mentiras | analisis/nucleo.py | `tests/test_exportar.py` | 2 | ✓ pasa |
| Extraer audio | Del video sale un audio mono a 16000 por segundo con el tramo pedido; si el video no existe, avisa | analisis/nucleo.py | `tests/test_extraer_audio.py` | 2 | ✓ pasa |
| Momentos tranquilos y alivio | Encuentra tramos calmos separados y los temas donde aflojan los dos | analisis/datos_alivio.py | `tests/test_alivio.py` | 5 | ✓ pasa |
| Palabras, grupos y posibles muletillas | Cuenta pares contiguos, repeticiones y muletillas por idioma sin cruzar frases ni mezclar idiomas | prensa/idioma.py | `tests/test_prensa_texto.py` | 7 | ✓ pasa |
| Postura y gesto sin identidad | Extrae manos y hombros visibles, puntajes de gesto sin identidad y conserva la protección ante falta de modelos | prensa/postura.py | `tests/test_prensa_postura.py` | 3 | ✓ pasa |
| Preparación de las pruebas en Chrome | El servidor de prueba entrega la página sólo en esta compu y reemplaza YouTube y MediaPipe. La pasada en Chrome se corre a mano | web/qa_web.py, web/qa_completo.py | `tests/test_pruebas_navegador.py` | 3 | ✓ pasa |
| Ritmo del habla | Mide palabras por minuto en cada frase, compara solo dentro del mismo idioma y calla si la muestra es corta o no hay espacios | prensa/idioma.py, prensa/publico/informe.js | `tests/test_prensa_ritmo.py` | 6 | ✓ pasa |
| Sensibilidad de los pesos | Con los pesos publicados nada cambia; con otros, dice cuántos picos y qué orden se mantienen | analisis/sensibilidad.py | `tests/test_sensibilidad.py` | 3 | ✓ pasa |
| Separar las frases de Chequeado | Cada frase queda con quien la dijo, según las etiquetas de nombre | analisis/nucleo.py | `tests/test_frases_referencia.py` | 2 | ✓ pasa |
| Sonrisas por tema | Cuenta sonrisas sólo en primeros planos y no informa temas con menos de 20 segundos | analisis/datos_gestos.py | `tests/test_sonrisas.py` | 3 | ✓ pasa |
| Unir turnos | Une lo seguido de la misma persona y corta si pasan más de 2 segundos o cambia quien habla | analisis/nucleo.py | `tests/test_turnos.py` | 2 | ✓ pasa |
| Volumen real | Un carácter por décima de segundo: silencio abajo, fuerte arriba. Falta probarlo con el audio real | analisis/datos_volumen.py | `tests/test_volumen.py` | 3 | ✓ pasa |

## Riesgo

| Función | Riesgo si se rompe | Estado | Qué hacer |
|---|---|---|---|
| Armar la línea de audio | alto | ✓ pasa | Ninguna |
| Chequeo de datos | alto | ✓ pasa | Ninguna |
| Cierre de la iteración | alto | ✓ pasa | Ninguna |
| Contracciones, elisiones y otros alfabetos | alto | ✓ pasa | Ninguna |
| Cortar en trozos | alto | ✓ pasa | Ninguna |
| Datos de la página | alto | ✓ pasa | Ninguna |
| Datos por segundo y por minuto | alto | ✓ pasa | Ninguna |
| Detectar rostros y advertir posible minoría | alto | ✓ pasa | Ninguna |
| Diagnóstico e instalación para prensa | alto | ✓ pasa | Ninguna |
| Encontrar ffmpeg | alto | ✓ pasa | Ninguna |
| Encontrar picos | alto | ✓ pasa | Ninguna |
| Entrevista completa | alto | ✓ pasa | Ninguna |
| Flags de Python | alto | ✓ pasa | Ninguna |
| Índice de tensión | alto | ✓ pasa | Ninguna |
| Informe de prensa y captura | alto | ✓ pasa | Ninguna |
| Informe por tema | alto | ✓ pasa | Ninguna |
| Medir la precisión de la transcripción | alto | ✓ pasa | Ninguna |
| Medir preguntas | alto | ✓ pasa | Ninguna |
| Medir voz y texto con modelos | alto | ✓ pasa | Ninguna |
| Notebook de Colab | alto | ✓ pasa | Ninguna |
| Página web | alto | ✓ pasa | Ninguna |
| Pantalla y controles de prensa | alto | ✓ pasa | Ninguna |
| Pasar al reloj del video | alto | ✓ pasa | Ninguna |
| Poner nombre a las voces | alto | ✓ pasa | Ninguna |
| Rastreo de caras y cuerpos | alto | ✓ pasa | Ninguna |
| Reconocer cada voz por ejemplos | alto | ✓ pasa | Ninguna |
| Registro local sin datos | alto | ✓ pasa | Ninguna |
| Remuestreo de audio en segundo plano | alto | ✓ pasa | Ninguna |
| Reproducir el resultado | alto | ✓ pasa | Ninguna |
| Ritmo y cortes de bloque | alto | ✓ pasa | Ninguna |
| Servidor local aislado | alto | ✓ pasa | Ninguna |
| Sincronizar una rama de revisión | alto | ✓ pasa | Ninguna |
| Textos de la pantalla en tres idiomas | alto | ✓ pasa | Ninguna |
| Transcribir por idioma con glosario y reloj | alto | ✓ pasa | Ninguna |
| Voz directa por segundo | alto | ✓ pasa | Ninguna |
| Comparar voces con Chequeado | medio | ✓ pasa | Ninguna |
| Exportar el resultado | medio | ✓ pasa | Ninguna |
| Extraer audio | medio | ✓ pasa | Ninguna |
| Momentos tranquilos y alivio | medio | ✓ pasa | Ninguna |
| Palabras, grupos y posibles muletillas | medio | ✓ pasa | Ninguna |
| Postura y gesto sin identidad | medio | ✓ pasa | Ninguna |
| Preparación de las pruebas en Chrome | medio | ✓ pasa | Ninguna |
| Ritmo del habla | medio | ✓ pasa | Ninguna |
| Sensibilidad de los pesos | medio | ✓ pasa | Ninguna |
| Separar las frases de Chequeado | medio | ✓ pasa | Ninguna |
| Sonrisas por tema | medio | ✓ pasa | Ninguna |
| Unir turnos | medio | ✓ pasa | Ninguna |
| Volumen real | medio | ✓ pasa | Ninguna |
