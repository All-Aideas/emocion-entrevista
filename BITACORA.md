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
