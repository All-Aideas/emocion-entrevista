# @funcion  Reproducir el resultado
# @criterio Dice qué coincide con lo publicado y frena si algo cambió o un guion se rompe. La corrida entera es python reproducir.py
# @riesgo   alto
# @archivos reproducir.py
import copy, pytest, reproducir as r
D = dict(serie=dict(M=[1, 2]), medias={"Lali": dict(Milei=80., Rosemblat=50.), "YPF": dict(Milei=60., Rosemblat=None), "Patria": dict(Milei=40., Rosemblat=55.)}, picos=[dict(q="Milei", t=100, v=90, cap="Lali", f="x")])
def comparar(n=D, **k): a = dict(hn=1, hv=1, sn=1, sv=1, pagina=b"a", publicada=b"a"); a.update(k); return r.comparar(n, D, **a)

def test_igual(): assert all(comparar().values()) and len(comparar()) == 6

def test_cada_diferencia_se_ve():
    otro = lambda f: (lambda d: (f(d), d)[1])(copy.deepcopy(D)); malas = lambda p: [k for k, ok in p.items() if not ok]
    assert malas(comparar(otro(lambda d: d["medias"]["YPF"].update(Milei=60.1)))) == ["promedio por tema"] and malas(comparar(otro(lambda d: d["picos"][0].update(t=101)))) == ["picos"]
    assert malas(comparar(otro(lambda d: d["serie"].update(M=[1, 3])))) == ["tension cada 5 segundos"] and malas(comparar(hn=2, sn=2, pagina=b"b")) == ["sonrisas", "datos por segundo y por minuto", "pagina web"]

def test_resultado_propio(capsys):
    n = copy.deepcopy(D); n["medias"]["Lali"]["Milei"] = 82.; n["picos"][0]["t"] = 110; assert r.comparar_propio(n, D) == 2 and "Picos que coinciden: 1 de 1" in capsys.readouterr().out

def test_un_guion_roto_frena(tmp_path, capsys):
    (tmp_path / "bien.py").write_text("print('hola')"); (tmp_path / "mal.py").write_text("raise ValueError('se rompio')")
    with pytest.raises(SystemExit, match="ROTO.*mal.py"): r.correr(tmp_path, "bien.py", "mal.py", "bien.py")
    out = capsys.readouterr().out; assert out.count("[OK]     bien.py") == 1 and "se rompio" in out
