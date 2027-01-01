"""Series por segundo y por minuto para la pantalla principal."""
import io, contextlib, json, numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    from informe import *
@paso
def generar_hud():
    N=8455; q=[""]*N; ten=[0]*N; vol=[0]*N; hz=[0]*N; act=[0]*N; neg=[0]*N
    v=S[(S.cobertura>0)&S.volumen.notna()].sort_values("volumen")   # si hablan a la vez, queda el mas fuerte
    lo,hi=v.volumen.quantile([.02,.99])
    for r in v.itertuples():
        t=int(r.t)
        if t>=N: continue
        q[t]=r.quien[0]; ten[t]=int(round(r.tension)); vol[t]=int(np.clip((r.volumen-lo)/(hi-lo)*99,3,99)); hz[t]=0 if np.isnan(r.tono) else int(r.tono); act[t]=int(np.clip(r.voz_activacion*100,0,99)); neg[t]=int(np.clip(r.texto_neg*100,0,99))
    pal=T.assign(m=(T.ini//60).astype(int),n=T.txt.str.split().str.len(),d=(T.fin-T.ini).clip(lower=.1)).groupby(["quien","m"])[["n","d"]].sum()
    M=[]
    for m in range(N//60+1):
        f={}
        for p in ("Milei","Rosemblat"):
            i=[t for t in range(m*60,min(N,m*60+60)) if q[t]==p[0]]
            if len(i)<3: f[p[0]]=None; continue
            h=[hz[t] for t in i if hz[t]]; w=pal.loc[(p,m)] if (p,m) in pal.index else None
            f[p[0]]=[round(np.mean([ten[t] for t in i])),round(np.mean(h)) if h else 0,round(w.n/w.d*60) if w is not None else 0,len(i)]
        M.append(f)
    json.dump(dict(q="".join(c or "-" for c in q),ten=ten,vol=vol,hz=hz,act=act,neg=neg,min=M),open("hud.json","w"),separators=(",",":"))
    print(len(M),"minutos",len(open("hud.json").read())//1000,"KB",M[50],pd.Series(q).value_counts().to_dict(), [ (m,x["M"][0]) for m,x in enumerate(M) if x["M"] and x["M"][0]>68])
if __name__ == "__main__": generar_hud()
