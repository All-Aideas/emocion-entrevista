"""Chequeo de datos: afirmacion, que muestran las fuentes y link. Revisado el 26/12/2026."""
import json
CH="https://chequeado.com/ultimas-noticias/chequeo-a-milei-en-gelatina-que-es-verdadero-falso-o-enganoso-de-la-entrevista-con-rosemblat/"
D=[
("Milei",356,"No coincide","El año pasado deportaron a 10.000 personas","Migraciones registró 772 expulsiones en 2025. Hubo 16.684 rechazos en frontera, que son otra cosa.","Chequeado",CH),
("Milei",704,"Coincide","La jubilación mínima es de 453 mil pesos","El haber de diciembre es de $453.797, sin contar el bono.","El Destape","http://www.eldestapeweb.com/economia/gobierno-confirmo-pasara-bono-70-000-jubilados-anses-puso-condicion-clave-aumente-2026112414140"),
("Rosemblat",707,"Coincide","El bono a jubilados está congelado desde marzo de 2024","Sigue en $70.000 desde esa fecha.","El Argentino","https://elargentino.com.ar/economia/23/12/2026/bono-congelado-los-70-000-pasaron-de-medio-haber-minimo-a-solo-el-15/"),
("Milei",775,"Coincide en parte","La pobreza saltó a 57% y hoy es 32%","El 32,3% es del INDEC. El 57% es una proyección de la UCA para un solo mes, después corregida. INDEC contra INDEC, bajó de 41,7% a 32,3%.","Chequeado",CH),
("Milei",None,"No coincide","Los jubilados tienen el doble de ingresos que cuando asumió","La cuenta está en dólares. En poder de compra, la mínima está 10,9% abajo de noviembre de 2023 y el resto, 10% arriba.","Chequeado",CH),
("Milei",1414,"Coincide en parte","Salieron de la pobreza 12 millones de personas","Parte de la misma proyección. Con datos del INDEC son 4,26 millones menos que al final del gobierno anterior, o 9,5 millones desde el pico de 2024.","Chequeado",CH),
("Milei",1420,"Coincide en parte","La pobreza infantil bajó de 70% a 42%","Compara mediciones distintas. En la del INDEC, de 0 a 14 años, pasó de 58,4% a 44,5%.","Chequeado","https://chequeado.com/nota/la-pobreza-aumento-al-323-en-el-primer-semestre-de-2026-y-alcanza-a-15-millones-de-personas-en-todo-el-pais/"),
("Milei",2548,"En discusión","Recibió un déficit de 15 puntos del PBI","Suma unos 5 del Tesoro y 10 del Banco Central. Los economistas no se ponen de acuerdo en si se pueden sumar.","Chequeado",CH),
("Milei",2903,"Coincide en parte","Ganó la elección de 2025 por 41 a 24","Es correcto contra el sello Fuerza Patria (40,8% a 24,5%). Con sus aliados provinciales, el peronismo llega a 33,6%, según Chequeado.","El Cronista","https://www.cronista.com/economia-politica/elecciones-2025-como-quedo-el-mapa-electoral-tras-las-legislativas/"),
("Rosemblat",2996,"Coincide en parte","ANDIS pagó 4 millones un remedio de 92 mil","Coincide con la acusación judicial, pero $92.000 es lo que pagó la empresa que lo revendió, no el precio de mercado. La causa sigue abierta.","Perfil","https://www.perfil.com/politica/causa-andis-spagnuolo-vuelve-a-quedar-citado-por-presuntas-maniobras-de-corrupcion-aW31U7y7hVM6"),
("Rosemblat",4531,"No coincide","El juez del caso $Libra lo sobreseyó 10 días después de que nombrara a su esposa","El nombramiento salió el 15 de julio y el sobreseimiento, el 23 de octubre: unos 100 días. Los 12 días son entre que el juez apartó a los querellantes y el nombramiento.","Rioja Libre","https://riojalibre.com.ar/martinez-de-giorgi-aparto-a-los-querellantes-de-libra-y-su-esposa-fue-designada-jueza-de-hurlingham/"),
("Milei",5935,"Coincide en parte","El Banco Central compró casi 18.000 millones de dólares este año","Llevaba 17.123 millones el día anterior a la entrevista.","El Cronista","https://www.cronista.com/finanzas-mercados/el-banco-central-compra-dolares-por-sexta-jornada-consecutiva-y-cierra-2026-pisando-el-acelerador/"),
("Milei",6293,"Coincide","La canasta alimentaria bajó medio punto","Bajó 0,5% en noviembre. En los diez meses previos había subido 29,1%, más que la inflación general.","Chequeado",CH),
("Rosemblat",8145,"Coincide en parte","El municipio de Río financió el show de los Stones de 2006","Puso cerca del 16%. El resto lo pagaron dos empresas de telefonía.","Al Jazeera","https://www.aljazeera.com/news/2006/2/19/rolling-stones-rock-rio"),
]
if __name__=="__main__":
    import numpy as np
    R=json.load(open("resultado.json"))["reloj"]; doble=int(np.interp(774,[r["audio"] for r in R],[r["hora"] for r in R])+11.7)
    out=[dict(q=q,t=t if t else doble,e=e,a=a,d=d,f=f,u=u) for q,t,e,a,d,f,u in D]; json.dump(sorted(out,key=lambda x:x["t"]),open("chequeo.json","w"),ensure_ascii=False,indent=1); print(len(out),"doble en",doble)
