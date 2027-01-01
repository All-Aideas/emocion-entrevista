# Emoción entrevista · Modo prensa

1 de enero de 2027 · Prototipo local para periodistas y redacciones.

Una persona sin conocimientos de programación puede revisar una declaración, conferencia
o entrevista y volver al fragmento exacto que motiva una observación. Se conserva el
ensayo original como referencia independiente y reproducible.

| Función | Criterio de aceptación | Riesgo |
|---|---|---|
| Voz directa | Con PCM de 16 kHz, medir RMS en dBFS y frecuencia fundamental en Hz por segundo. Separar silencios y falta de periodicidad. Marcar subidas frente a la propia pista con tiempo y magnitud, aun sin texto. | Alto |
| Idioma | Auto o ES, EN, PT, FR, DE, IT. Respetar selección y glosario, sin nombres prefijados. Separar polaridad textual por modelo de las medidas acústicas. Otro idioma nunca hereda español. | Alto |
| Revisión | Mostrar palabras y pares frecuentes, posibles muletillas, repeticiones y fragmentos con tiempo. Exportar SRT y datos con configuración, versiones, tiempos y faltantes. Permitir volver al instante en el archivo. | Medio |
| Privacidad | La vista local siempre es una imagen protegida. Detectar y seguir caras con números efímeros y señalar posible minoría con modelo opcional. Ni falla, ni adulto estimado, ni cara no detectada habilitan imagen nítida. Sin identificación ni grabación del original. | Alto |
| Gestos y postura | Si existen los modelos y MediaPipe, agregar gestos observables y articulaciones visibles. No heredar nombres, ropa o posiciones del ensayo anterior. Mantener protección si faltan. | Medio |
| Rendimiento | Si la transcripción se atrasa en un archivo, pausar y reanudar la fuente para evitar huecos. En vivo priorizar voz e informar intervalos perdidos. | Alto |
| Fuentes | Archivo local, cámara con micrófono o pestaña con audio, incluido YouTube desde un enlace validado con permiso del navegador. Análisis progresivo, cola acotada, fin y cancelación liberan dispositivos. | Alto |
| Instalación | Diagnóstico de Python, recursos, módulos, modelos y disponibilidad de audio. Arranque local sin ejecutable propio ni cuenta. Instrucciones iguales para agentes. | Alto |
| Regresión | QA del proyecto y reproducción del análisis histórico. Verificar navegador, privacidad, señal sintética y al menos un audio con voz. Registrar pendientes reales. | Alto |

## Límites de uso

La unidad de análisis acústico es una pista, que puede mezclar voces y ruido.
El periodista revisa el original antes de atribuir una cita o interpretar un cambio.
No se infieren estados mentales, mentiras, identidad ni edad legal. No se modifica
la emisión de origen. La protección de la vista no anonimiza texto, voz ni fuente.
La publicación de material de terceros y el envío de postulaciones quedan separados.
