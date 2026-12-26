# Estado de verificación

Revisión del 26 de diciembre de 2026.

| Componente | Alcance del control |
| --- | --- |
| Cálculo | Pruebas locales de segmentación, asignación, escala, reloj, picos y ventanas, con datos de prueba. |
| Publicación | Coherencia entre el notebook y sus fuentes, agregados por minuto, referencias, figura y archivo HTML. |
| Interfaz | Chrome en escritorio y anchos de pantalla móvil. Reproductor y consultas libres simulados. Se contempla una carga fallida de YouTube. |
| Procesamiento completo | Los JSON proceden de una ejecución previa. Esta revisión no volvió a descargar el audio ni ejecutó los modelos en GPU. |
| Seguimiento visual | Se registró una prueba histórica con un video de tres planos. Queda pendiente comprobar el seguimiento con la emisión original integrada en la página. |

Los controles técnicos no aportan validación psicológica ni miden el sesgo de los modelos. Las instrucciones para repetirlos se encuentran en [METODOLOGIA.md](METODOLOGIA.md#reproduccion).
