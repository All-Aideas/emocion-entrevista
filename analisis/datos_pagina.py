import io, contextlib, json, numpy as np, pandas as pd, nucleo
with contextlib.redirect_stdout(io.StringIO()):
    from informe import *
    base=dict(nucleo.PESOS); vac=pd.DataFrame(columns=["t","quien","cara_neg"]); rk={}
    def medias(w):
        nucleo.PESOS.clear(); nucleo.PESOS.update(w); s=serie_tension(vac,T,["Milei","Rosemblat"],0,8455); s["cap"]=s.t.map(cap); s=s[s.cobertura>0]
        g=s.groupby(["quien","cap"]).tension.agg(["mean","size"]); return g[g["size"]>=30]["mean"]
    rk["elegidos"]=medias(base)
    for k in base:
        if k!="cara_neg": rk["sin "+k]=medias({a:b for a,b in base.items() if a!=k})
    rk["solo voz"]=medias({k:v for k,v in base.items() if k!="texto_neg"}); rk["iguales"]=medias({k:1 for k in base})
    nucleo.PESOS.clear(); nucleo.PESOS.update(base)
if __name__=="__main__":
    for p in ("Milei","Rosemblat"):
        print(p); [print("  ",n.ljust(20),[f"{c} {v:.0f}" for c,v in r[p].nlargest(4).items()],"| Libra puesto",int(r[p].rank(ascending=False)["Caso $Libra"])) for n,r in rk.items()]
    f=lambda t:f"{int(t)//3600}:{int(t)%3600//60:02d}:{int(t)%60:02d}"
    with contextlib.redirect_stdout(io.StringIO()): P=picos(S,6,60); Q=medir_preguntas(unir_turnos(T),S)
    B={}
    for p,g in S[S.cobertura>0].groupby("quien"):
        m=g.groupby(g.t//5).tension.mean().reindex(range(1691)); B[p]=[None if np.isnan(v) else int(round(v)) for v in m]
    corto=lambda s,n:(s[:n].rsplit(" ",1)[0]+"…") if len(s)>n else s
    def frase(q,t):
        w=T[(T.quien==q)&(T.fin>t-3)&(T.ini<t+4)]; return corto(" ".join(w.txt),90)
    tabla=S[S.cobertura>0].groupby(["cap","quien"]).tension.agg(["mean","size"]).round(1).unstack()
    D=dict(cap=[[c,x] for c,x in CAP],serie=B,picos=[dict(q=r.quien,t=int(r.t),v=round(r.tension),cap=cap(r.t),f=frase(r.quien,r.t)) for r in P.itertuples()],
      preg=[dict(p=r.pregunto,r=r.respondio,t=int(r.t),v=round(r.durante),a=None if pd.isna(r.antes) else round(r.antes),cap=cap(r.t),f=corto("…"+r.pregunta[-110:].split(" ",1)[-1] if len(r.pregunta)>110 else r.pregunta,112)) for r in Q.itertuples()],
      medias={c:{q:(None if (c not in tabla.index or not tabla["size"][q].get(c,0)>=30) else tabla["mean"][q][c]) for q in ("Milei","Rosemblat")} for c,_ in CAP})
    json.dump(D,open('datos.json','w'),ensure_ascii=False,separators=(",",":")); print(len(json.dumps(D)))
    for x in D["picos"]: print(x["q"],f(x["t"]),x["v"],x["cap"],"|",x["f"])
