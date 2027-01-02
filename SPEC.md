# Emoción entrevista · Modo prensa

### EMO-23 · Verificar la estimación de edad

- La detección de posibles menores es un requisito. El desenfoque permanente y la
  cobertura de todas las caras detectadas siguen activos aunque falle la estimación.
- Antes de indicar que está lista, verificar la huella de los pesos, cargarlos con
  ONNX Runtime en CPU y obtener nueve valores finitos. Si faltan, informar el modo
  parcial desde el inicio. La revisión de edad debe devolver error en ese caso.
- Admitir instalación sin red desde el archivo oficial, sin ejecutar código remoto.
  Probar con una imagen de control que la ruta de caras usa el modelo. El rango
  10 a 19 incluye adultos. Un aviso requiere revisión y no certifica una edad.

### Validación con un caso real · 01/01/2027

- Medir el error por palabra contra un texto escrito a mano y contar aparte las negaciones perdidas.
- Fragmentos, umbrales y controles fijados antes de medir, en [VALIDACION.md](VALIDACION.md). Publicar también lo que falle.
- Lectura de labios: experimento separado. No entra en la herramienta sin código y pesos de uso libre y sin pasar el control.

### Idiomas, ritmo y vivos · 01/01/2027 · Revisión de Claude

- Una negación contraída («isn't», «n'est pas», «keine») invierte la polaridad. Un saludo no opina.
  Los artículos pegados y las palabras funcionales no aparecen como temas. Sin espacios, no se cuenta.
- Ritmo en palabras por minuto, comparado solo dentro del mismo idioma y con muestra suficiente.
- El audio se corta en una pausa cerca de los 12 segundos, sin perder ni repetir muestras.
- Pantalla en español, inglés y portugués, con las mismas claves. Sigue al navegador y recuerda la elección.
- Con un modelo lento, avisar antes de un vivo y ofrecer el liviano. Nada se descarga sin pedirlo.
- Si los grupos de 0 a 19 años suman la mitad, avisar posible menor aunque ningún grupo domine.

### Revisión transversal · 01/01/2027 · EMO-24, KIT-1 y KIT-10

- Ante un fallo de voz, texto o video, la respuesta y el recorrido muestran la
  función de origen, el archivo del proyecto, la línea, la clase del error y una
  causa segura. Nunca deben exponer valores, rutas absolutas ni la entrada original.
- El QA debe fallar ante código sin responsable de prueba, pruebas eliminadas, metadatos
  incompletos o una función registrada por duplicado. La matriz conserva el resultado real.
- Sincronizar una revisión en un clon limpio, solo con repositorio, rama de origen,
  base y revisión exactos. Diagnóstico por defecto. Ante trabajo local, divergencia,
  ramas ocupadas o cambios remotos, frenar sin pisar ni publicar nada.
- Probar los controles en Chrome a 1440, 768 y 390 px, con ancho, solapamiento, tamaño
  de letra y contraste verificados. Incluir la prueba de pantalla en el QA habitual.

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
