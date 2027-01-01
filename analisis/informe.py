import json, numpy as np, pandas as pd
from nucleo import *
import os
# resultado.json: salida del notebook, con la transcripcion (no se publica). medidas.json: los mismos numeros, sin el texto.
@paso
def cargar():
    j=json.load(open('resultado.json' if os.path.exists('resultado.json') and not os.environ.get('SIN_TEXTO') else 'medidas.json',encoding='utf-8'))
    if 'txt' not in j['trozos'][0]: [x.update(txt=('· '*x['n']).strip()) for x in j['trozos']]
    return j
j=cargar()
R=pd.DataFrame(j['reloj']); 
# alineacion.json: [segundo del audio de Chequeado, atraso respecto del video], medido contra el sonido original de la entrevista
AL=json.load(open('alineacion.json')); T=a_reloj_video(pd.DataFrame(j['trozos']),dict(audio=[a for a,_ in AL],hora=[a+d for a,d in AL]),0,suavizar=False)
CAP=[("Apertura",0),("Jubilados",58),("Economía y guerra",1224),("Amas de casa",1561),("ANDIS y Karina Milei",2981),("Casta y Justicia",3454),("Patria",3958),("Caso $Libra",4175),("Malvinas",4733),("Estados Unidos",5295),("Recesión",6004),("YPF",6627),("Elecciones 2027",7339),("Victoria Villarruel",7394),("Lali",7980),("Cierre",8382)]
cap=lambda t:[c for c,x in CAP if t>=x][-1]
S=serie_tension(T,["Milei","Rosemblat"],0,8455)
S["cap"]=S.t.map(cap); hab=S[S.cobertura>0]
@paso
def mostrar_informe():
    f=lambda t:f"{int(t)//3600}:{int(t)%3600//60:02d}:{int(t)%60:02d}"
    d=(R.hora-R.audio).diff(); print("saltos mayores:",[(f(R.hora[i]+11.7),round(d[i],1)) for i in d.nlargest(6).index],"| segundos sin audio:",round((R.hora-R.audio).iloc[-1]))
    print(hab.pivot_table(index="cap",columns="quien",values="tension",aggfunc=["mean","size"]).loc[[c for c,_ in CAP if c in set(hab.cap)]].round(1).to_string())
    print("seg hablados",hab.groupby("quien").size().to_dict(),"%>70",hab.groupby("quien").tension.apply(lambda x:round((x>70).mean()*100,1)).to_dict()); print("palabras",T.groupby("quien").txt.apply(lambda s:s.str.split().str.len().sum()).to_dict())
    P=picos(S,7,60)
    for r in P.itertuples(): 
        w=T[(T.quien==r.quien)&(T.fin>r.t-6)&(T.ini<r.t+6)]; v=S[(S.quien==r.quien)&S.t.between(r.t-3,r.t+3)]
        print(f"{r.quien} {f(r.t)} {r.tension} {cap(r.t)} vol{v.volumen.mean():.0f} tono{v.tono.mean():.0f} act{v.voz_activacion.mean():.2f} neg{v.texto_neg.mean():.2f} |"," ".join(w.txt)[:230])
    Q=medir_preguntas(unir_turnos(T),S); Q.to_json('preguntas.json',orient='records',force_ascii=False); print(len(Q),Q.pregunto.value_counts().to_dict())
    for q,g in Q.groupby("pregunto"):
        for r in g.head(9).itertuples(): print(f"[{q}] {f(r.t)} durante {r.durante} antes {r.antes} habla {r.habla} {cap(r.t)} | {r.pregunta[-190:]} => {r.respuesta[:130]}")
if __name__ == "__main__": mostrar_informe()
