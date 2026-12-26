# STATUS (26/12/2026)
- Hecho: entrevista completa procesada en Colab (voz, tono, texto, hablantes).
- Hecho: pantalla azul nueva. La entrevista es la pantalla principal, con el rastreo encima de los dos; al lado, un recorte en vivo de cada cara, línea de tiempo y minuto a minuto.
- Hecho: chequeo de 14 datos con fuentes (10 de Milei, 4 de Rosemblat).
- Artifact privado: slug f4b114ca-efce-44b8-a56f-8ac9f3edb2f9. En claude.ai no se puede mostrar YouTube: se ven los datos y un enlace.
- Hecho: alivio, momentos tranquilos y positivos; `reproducir.py` probado en un clon limpio con entorno nuevo.
- El artifact acepta un archivo de video y lo rastrea ahí mismo. Con link público, Claude no entrega los modelos y ese rastreo no carga: para compartir completo hace falta la web.
- El video real de YouTube carga en localhost. Falta revisar el rastreo sobre la entrevista real.
- Pruebas: 23 del cálculo y la prueba web pasan. El rastreo se probó capturando la pestaña con un video de prueba de tres planos (general, camisa celeste, remera negra), no con el YouTube real.
- Web: proyecto de Firebase `emocion-entrevista` creado (sin Analytics ni Gemini). Falta publicar con `publicar.bat`: Cloud Shell no recibió la credencial.
