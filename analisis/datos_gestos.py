"""Sonrisas medidas en los primeros planos de toda la entrevista (gestos.json, 2 cuadros por segundo). Genera sonrisas.json."""
import io, contextlib, json, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    from informe import cap, CAP, paso
N = ["t", "q", "dos", "ancho", "jaw", "ceno", "cejas", "son", "lab", "mx", "my", "ojo"]
D = pd.DataFrame([r + [None] * (12 - len(r)) for r in json.load(open("gestos.json"))], columns=N)
F = D[(D.ancho >= 9) & (D.dos == 0) & D.q.isin(["M", "R"])].copy()   # solo primeros planos: en el general la cara es muy chica
F["son"] = F.son.astype(float); F["cap"] = F.t.map(cap); F["s"] = F.son >= 35
def tema(q, minimo=40):   # minimo 20 segundos en primer plano
    g = F[F.q == q].groupby("cap").s.agg(["mean", "size"]); g = g[g["size"] >= minimo]; return {c: round(100 * g["mean"][c]) for c, _ in CAP if c in g.index}
def momentos(q, n=3, lado=8):
    d = F[F.q == q].groupby(F.t.astype(int) // lado * lado).son.agg(["mean", "size"]); d = d[d["size"] >= 8].sort_values("mean", ascending=False); el = []
    for t in d.index:
        if all(abs(t - x) > 90 for x in el): el.append(int(t))
        if len(el) == n: break
    return [dict(q=q, t=t, v=round(d["mean"][t]), cap=cap(t)) for t in el]
@paso
def generar_sonrisas():
    R = dict(total={q: round(100 * F[F.q == q].s.mean()) for q in "MR"}, seg={q: int((F.q == q).sum() // 2) for q in "MR"}, tema={q: tema(q) for q in "MR"}, momentos=momentos("M") + momentos("R"), palermo=round(100 * F[(F.q == "M") & F.t.between(4081, 4161)].s.mean()))
    json.dump(R, open("sonrisas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False))
    print("sensibilidad al umbral:", {u: [c for c, _ in sorted(((c, ((F.q == "M") & (F.cap == c) & (F.son >= u)).sum() / max(1, ((F.q == "M") & (F.cap == c)).sum())) for c, _ in CAP if ((F.q == "M") & (F.cap == c)).sum() >= 40), key=lambda x: -x[1])[:3]] for u in (25, 35, 45, 55)})
if __name__ == "__main__": generar_sonrisas()
