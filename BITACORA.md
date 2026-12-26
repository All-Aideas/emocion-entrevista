# BITÁCORA
## 26/12/2026
- Creado el notebook.
- La QA detectó que el índice por percentil inflaba el ruido de los tramos tranquilos. Se cambió por una escala en desvíos propios y se agregó una prueba.
- El navegador en la nube no conecta con Colab; el Chrome de César sí.
- YouTube rechazó la descarga (403). Se usó el audio público de Chequeado: faltan 471 s.
- faster-whisper falló por PyAV y CUDA 12. Se pasó a openai-whisper, el del cuaderno anterior de César.
- Voces: 99,9% (Milei) y 100% (Rosemblat) de acierto en tramos no vistos.
- Los picos caían en silencios por el suavizado. Se limitaron a cuando la persona habla.
- Desfase con YouTube: 11,7 s, verificado en tres frases (error de unos 2 s).
- Proyecto renombrado a Emoción entrevista.
- El video entra incrustado con el reproductor oficial en vez de descargarse.
- La transcripción completa queda fuera del repo público.
- Sumado el chequeo de datos (`analisis/chequeo.py`). Etiquetas neutras: coincide, coincide en parte, no coincide, en discusión.
- Límite conocido: cuando los dos se pisan, alguna frase queda asignada al otro (por ejemplo, 2:15:07).
- Rediseño completo pedido por César: azul, video principal, rastreo sobre el video, minuto a minuto.
- Error grave corregido en `a_reloj_video`: el final de cada frase se convertía dos veces y quedaba hasta 111 s corrido. Afectaba índice, picos, promedios y preguntas publicados antes. La conclusión cambió: a Milei lo tensó más Lali, no ANDIS. Prueba nueva: la frase conserva su duración.
- La hora de cada fragmento traía unos 2 s de ruido. Se filtra sin tocar los cortes reales, con su prueba.
- César no veía la entrevista como pantalla principal. Se quitaron los paneles que la tapaban, se sumó el seguimiento del cuerpo (caras chicas y de perfil en el plano general) y un recorte en vivo por persona.
- "Fuera de su base" ya no usa el giro de la cabeza: cambiaba con cada cámara.
- Se separaron las medidas del texto (`analisis/medidas.json`) para que cualquiera recalcule sin la transcripción completa.
- Hallazgo: hablando de Palermo (1:07:40) la prensa vio a Milei sonreír, pero su voz marcó 48. La activación no distingue enojo de entusiasmo.
- Reproducción desde el audio en Colab: idéntica (12 de 12 picos, 0,00 de diferencia).
- El artifact puede arrancar solo con el rastreo grabado (puntos, sin imagen). Falta la grabación, que necesita el permiso de César para compartir la pestaña.
- Otra IA rehízo `main` con un diseño sobrio. Esta versión quedó en la rama `pantalla-azul` hasta que César elija.
- Con el archivo original se midió el desfase real de los datos: entre 1 y 4 s según el tramo. Se alineó contra el sonido y aparecieron los 17 cortes del audio de Chequeado. Un pico se movió 34 s (0:51:02 a 0:51:36). Las conclusiones no cambiaron.
- Rastreo offline con MediaPipe (`analisis/rastreo.py`): nombres correctos en los 26 cuadros revisados a ojo.

## 26/12/2026 · Reproductor desde el comienzo

- El video del artifact arranca en 0:00:00 (primer minuto) y sigue con los 15 momentos. No está la entrevista completa: son 6:19 de fragmentos.
- Controles sobre el video: reproducir, pausar, −5 y +5 segundos, sonido, tiempo, barra de avance y pantalla completa. Teclas: espacio, K, M, F y flechas.
- Sonido activado por defecto. Si el navegador lo bloquea, se activa con el primer toque.
- Cada fragmento se baja entero antes de reproducirse, para que adelantar y retroceder funcione siempre.
- QA web 1 a 9 y `reproducir.py`: bien. Artifact, versión 1798296719-ab44.

## 26/12/2026 · Entrevista completa en el artifact

- La pantalla central muestra la entrevista entera, 2:20:54, desde 0:00:00. Los momentos son atajos.
- Rastreo de toda la entrevista: 6 veces por segundo (`analisis/completo.py`). `analisis/armar_completo.py` corta el video en 145 partes de alrededor de un minuto, en los momentos más silenciosos, y empaqueta los puntos.
- Límite de Claude: 256 MiB por versión. El original pesa 387 MB; se comprimió a 227 MB, misma resolución (640×360) y sonido en mono. El rastreo ocupa 34 MB.
- Huecos de rastreo de hasta 1 segundo: se unen la pose anterior y la siguiente.
- Pruebas: `web/qa_completo.py` (saltos, arrastre, paso entre partes, final) y `web/qa_web.py` 1 a 9.
- El video y las partes no van al repo.

## 26/12/2026 · main

- `main` pasa a tener la pantalla azul con la entrevista completa. El diseño sobrio quedó en la rama `diseno-sobrio`, sin perder commits.
- Historial revisado antes de abrir el repo: sin claves, correos ni rutas personales.

## 26/12/2026 · Revisión externa

- Se agregó `analisis/sensibilidad.py` y sus resultados al README, los pesos efectivos y los límites: una sola entrevista, pesos sin validación científica y modelo de voz entrenado en inglés.
- Pendiente de César: licencia del repo. Para después: aplicar el mismo cálculo a otras entrevistas.
