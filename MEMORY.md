# MEMORY
Criterios que no cambian de una versión a otra.

**Qué se dice**
- Se mide a los dos, Milei y Rosemblat, con las mismas reglas.
- No se publica un veredicto de verdad o mentira. Lo verificable va al chequeo, con fuentes.
- «Tensión» es un índice de señales observables. «Positivo» describe cómo sonaron, no que estuvieran felices.
- Lo firme es el orden de los temas. Los picos puntuales dependen más del cálculo.

**Cómo se ve**
- Fondo azul. La entrevista es la pantalla principal y arranca desde el comienzo; los momentos son atajos.
- Encima del video va solo el rastreo y los controles. Los recortes de cada cara y la voz van al costado.
- Sonido activado por defecto. Si el navegador lo bloquea, se activa con el primer toque.
- Sobre el reproductor de YouTube no se dibuja nada.

**Cómo se trabaja**
- La página se edita en `web/plantilla.html` y se arma con `web/armar_web.py`. `docs/index.html` no se toca a mano.
- Si cambia `nucleo.py`, `modelos.py` o `test_nucleo.py`, hay que rearmar el notebook: `cd analisis && python armar.py`.
- Antes de subir: `python reproducir.py`, las pruebas del cálculo y las de la página.
- Sin reconocimiento facial: posición en el plano general y ropa en los primeros planos.
- El video, el audio y la transcripción completa no van al repo.
