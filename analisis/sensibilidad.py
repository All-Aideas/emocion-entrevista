'''Sensibilidad: que pasa con los picos y el orden de los temas si cambian los pesos del indice. Uso: python sensibilidad.py (menos de 5 minutos)'''
import io,contextlib,os,sys,itertools
os.environ['SIN_TEXTO']='1';os.chdir(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,'.')
import numpy as np,pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import nucleo,informe
    from nucleo import paso
B=dict(nucleo.PESOS);SE=list(B);t0=sum(B[k] for k in SE)
def corre(w):
    nucleo.PESOS.clear();nucleo.PESOS.update(w)
    with contextlib.redirect_stdout(io.StringIO()):
        S=nucleo.serie_tension(informe.T,["Milei","Rosemblat"],0,8455);P=nucleo.picos(S,7,60)
    S["cap"]=S.t.map(informe.cap);h=S[S.cobertura>0];g=h.groupby(["quien","cap"]).tension.agg(["mean","size"]);g=g[g["size"]>=60]["mean"]
    return S,P,g
S0,P0,g0=corre(B)
V={'iguales':{k:1 for k in SE}}
V.update({f'sin {k}':{j:B[j] for j in SE if j!=k} for k in SE});V['sin el modelo entrenado en ingles']={k:B[k] for k in SE if not k.startswith('voz_')};V['solo el modelo en ingles']={k:B[k] for k in SE if k.startswith('voz_')}
def comp(w):
    w={k:w.get(k,0) for k in B};S,P,g=corre(w);r={}
    for q in ('Milei','Rosemblat'):
        a=P0[P0.quien==q].t.values;b=P[P.quien==q].t.values;r[q[0]+'_picos']=sum(any(abs(x-y)<=10 for y in b) for x in a);r[q[0]+'_n']=len(a)
        r[q[0]+'_mismo_max']=bool(abs(a[0]-b[0])<=10) if len(b) else False
        x,y=g0[q].align(g[q],join='inner');r[q[0]+'_orden']=round(x.corr(y,method='spearman'),2);r[q[0]+'_top']=g[q].idxmax();r[q[0]+'_lali']=int(g[q].rank(ascending=False).get('Lali',0))
    return r
@paso
def mostrar_sensibilidad(n=200):
    print('pesos efectivos',{k:round(B[k]/t0*100) for k in SE})
    print(P0[['quien','t','tension']].to_string());print(g0.unstack(0).round(1).to_string())
    D=pd.DataFrame({n_:comp(w) for n_,w in V.items()}).T;print(D.to_string())
    rng=np.random.default_rng(7);R=[]
    for _ in range(n):
        m={k:B[k]*rng.uniform(.5,1.5) for k in SE};R.append(comp(m))
    R=pd.DataFrame(R);print(f'{n} combinaciones, pesos +-50%')
    for q in 'MR': print(q,'picos que se mantienen',round(R[q+'_picos'].mean(),2),'de',R[q+'_n'][0],'| min',R[q+'_picos'].min(),'| mismo maximo %',round(R[q+'_mismo_max'].mean()*100),'| orden temas mediana',R[q+'_orden'].median(),'min',R[q+'_orden'].min(),'| Lali 1o %',round((R[q+'_lali']==1).mean()*100),'top3 %',round((R[q+'_lali'].between(1,3)).mean()*100))
if __name__=='__main__': mostrar_sensibilidad()
