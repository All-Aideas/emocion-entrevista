"""Momentos tranquilos, momentos que sonaron mas positivos y temas que aflojaron la tension."""
import io, contextlib, json, numpy as np, pandas as pd, nucleo
with contextlib.redirect_stdout(io.StringIO()):
    from informe import *
P2 = ("Milei", "Rosemblat"); corto = lambda s, n=95: (s[:n].rsplit(" ", 1)[0] + "…") if len(s) > n else s
z = lambda s: (s - s.median()) / (s.quantile(.84) - s.quantile(.16)) * 2
H = S[S.cobertura > 0].copy()
# positivo = voz con valencia mas alta y texto menos negativo que lo habitual de esa misma persona
H["pos"] = pd.concat([-(z(d.voz_neg) + z(d.texto_neg)) / 2 for _, d in H.groupby("quien")])
def ventanas(p, col, asc, n=3):
    d = H[H.quien == p].set_index("t"); g = d[col].reindex(range(8455)).rolling(30, center=True, min_periods=18 if p == "Milei" else 10).mean().dropna().sort_values(ascending=asc); el = []
    for t in g.index:
        if t > 60 and all(abs(t - x) > 240 for x in el): el.append(int(t))
        if len(el) == n: break
    out = []
    for t in el:
        w = T[(T.quien == p) & (T.fin > t - 13) & (T.ini < t + 15)]
        k = w[w.txt.str.split().str.len() >= 5]; k = (k if len(k) else w); j = (k.texto_neg + k.voz_neg).idxmin()   # la frase mas liviana del tramo
        out.append(dict(q=p, t=int(w.ini.iloc[0]), v=int(round(d.tension.reindex(range(t - 15, t + 15)).mean())), cap=cap(t), f=corto(" ".join(w.txt.loc[j:]))))
    return out
def alivio(s, lado=240, minimo=20):
    """Tension de cada uno en los 4 minutos antes y despues de cada cambio de tema."""
    out = []
    for (a, _), (b, y) in zip(CAP, CAP[1:]):
        f = dict(de=a, a=b, t=y)
        for p in P2:
            d = s[(s.quien == p) & (s.cobertura > 0)]; u, v = d[d.t.between(y - lado, y - 1)].tension, d[d.t.between(y, y + lado)].tension
            f[p[0]] = [int(round(u.mean())), int(round(v.mean()))] if min(len(u), len(v)) >= minimo else None
        out.append(f)
    return out
baja = lambda f: min(f["M"][0] - f["M"][1], f["R"][0] - f["R"][1]) if f["M"] and f["R"] else -99   # aflojan los dos
if __name__ == "__main__":
    A = alivio(S); D = dict(calma=[x for p in P2 for x in ventanas(p, "tension", True)], positivo=[x for p in P2 for x in ventanas(p, "pos", False)], alivio=sorted([f for f in A if baja(f) >= 5], key=baja, reverse=True))
    if T.txt.str.len().sum(): json.dump(D, open("alivio.json", "w"), ensure_ascii=False, indent=1)
    for k in ("calma", "positivo"): [print(k, x) for x in D[k]]
    print("ALIVIO", [(f["de"], f["a"], f["M"], f["R"]) for f in D["alivio"]])
    base = dict(nucleo.PESOS); vac = pd.DataFrame(columns=["t", "quien", "cara_neg"])
    for n, w in [("sin " + k, {a: b for a, b in base.items() if a != k}) for k in base if k != "cara_neg"] + [("iguales", {k: 1 for k in base})]:
        nucleo.PESOS.clear(); nucleo.PESOS.update(w)
        with contextlib.redirect_stdout(io.StringIO()): r = sorted(alivio(serie_tension(vac, T, list(P2), 0, 8455)), key=baja, reverse=True)
        print(n.ljust(20), [(f["a"], baja(f)) for f in r[:3]])
