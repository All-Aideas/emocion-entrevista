# Validación con una entrevista real en inglés

Protocolo escrito el 1 de enero de 2027, antes de medir. Si algo cambia después de ver un
resultado, se anota acá con la fecha y el motivo.

## El caso

Jensen Huang, director de Nvidia, ante el Comité de Bancos del Senado de EE. UU., 3 de
diciembre de 2026. «Protecting America's AI Advantage: Oversight of US Export Controls».

- Video para medir: [WSJ](https://www.youtube.com/watch?v=r5yzK63EIBc). En las miniaturas revisadas se lo ve de frente,
  en pantalla dividida con el senador.
- Control: [PBS](https://www.youtube.com/watch?v=WB6H2CXILKw) y [AP](https://www.youtube.com/watch?v=d-jQsrSTNhY).
- Texto de apoyo: [Tech Policy Press](https://www.techpolicy.press/transcript-of-nvidia-ceo-jensen-huangs-testimony-before-the-senate-banking-committee).
  Es automático y puede tener errores. No sirve como verdad sin corregirlo de oído.

Por qué este: es el único testigo que figura en la transcripción. La audiencia es posterior a los modelos,
así que no pudieron aprenderla. El segundo caso es Mark Zuckerberg, Comité Judicial, 31 de
enero de 2024. Tiene [acta oficial](https://www.govinfo.gov/content/pkg/CHRG-118shrg57444/html/CHRG-118shrg57444.htm), pero son cinco testigos.

El video no se descarga ni se sube. Se reproduce en YouTube y se comparte la pestaña.

## Prueba 1 · Transcripción

Tres fragmentos de dos minutos, elegidos por regla y no por cómo salen:

1. Los primeros dos minutos de la declaración inicial de Huang.
2. Desde su primera respuesta a la senadora Warren.
3. Desde su primera respuesta a partir de la hora 2:00:00 del video.

Pasos:

1. `python iniciar.py --rapido` una sola vez. Después abrir `prensa.bat`.
2. YouTube, pegar el enlace, idioma English, glosario `Jensen Huang, Nvidia, Megaspeed, Warren`.
3. Compartir la pestaña con audio, reproducir el fragmento, finalizar y bajar el informe JSON.
4. Escribir de oído lo que se dijo en un `.txt`, con todas las voces y sin mirar los subtítulos.
5. `python scripts/precision.py prensa.json referencia.txt`.

Los números se escriben como los muestra el subtítulo: «5» y «five» cuentan como distintos.

**Pasa si**, en cada fragmento, el error por palabra (WER) es 15 % o menos, no hay negaciones
perdidas o agregadas y no quedan tramos faltantes. Son umbrales propuestos por este proyecto,
no un estándar. Se publican los tres resultados, también si fallan. Seis minutos de una
persona no demuestran que funcione con cualquier acento.

## Prueba 2 · Resumen

La herramienta todavía no resume. El resumen se hace aparte: hasta ocho puntos, cada uno con
el minuto exacto y quién habla. Una persona escucha cada minuto. **Pasa si** todos los puntos
están respaldados por el video. Un punto sin respaldo se informa y se saca.

## Experimento aparte · Lectura de labios

Existe con código abierto y paper, pero **usa un modelo de IA**. No encontramos un método
preciso de habla libre que no lo use. «Reproducible» acá significa código, pesos y versión fijos.

| Opción | Error publicado, solo video | Condición |
|---|---|---|
| [Auto-AVSR](https://github.com/mpc001/auto_avsr), inglés ([paper](https://arxiv.org/abs/2303.14307)) | 20,3 % en charlas del conjunto LRS3, según su repositorio | Código Apache 2.0. Los pesos pueden tener condiciones propias. |
| [Modelos multilingües](https://github.com/mpc001/Visual_Speech_Recognition_for_Multiple_Languages), español ([paper](https://arxiv.org/abs/2202.13084)) | 44,5 % | Solo uso no comercial y de comparación. No puede ir dentro de la herramienta. |

Un [estudio independiente](https://arxiv.org/abs/2311.14063) midió la familia Auto-AVSR con videos nuevos. El
error pasó de 19,1 % a 38,6 %. También vio fallas donde inventa frases que nadie dijo.

Cómo se prueba, sin sumarlo a la herramienta:

1. Los mismos tres fragmentos, solo donde Huang habla, está de frente y es el único rostro recortado. Sin audio.
2. Misma referencia escrita a mano y mismo `precision.py`.
3. Control: comparar cada lectura con la referencia de otro fragmento. Si el error es parecido,
   el modelo está adivinando y no leyendo.
4. Informar error, negaciones y porcentaje del tiempo en que se pudo usar.

**Regla de uso.** Aunque funcione, solo serviría como pista cuando el audio de una declaración
pública se corta o tiene ruido. Nunca para publicar una cita, ni para leer una charla privada o
a alguien con el micrófono apagado. Si el error supera 25 % en cualquier fragmento, no entra.

## Resultados

Pendiente. Nada de esto se midió todavía.
