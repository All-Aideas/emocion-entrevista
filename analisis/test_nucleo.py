import json, subprocess, numpy as np, pandas as pd, pytest, nucleo as n

def P(ini, fin, txt): return dict(ini=ini, fin=fin, txt=txt)
@pytest.fixture(scope="module")
def video(tmp_path_factory):
    v = str(tmp_path_factory.mktemp("v") / "v.mp4")
    subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","testsrc=s=640x360:d=6:r=25","-f","lavfi","-i","sine=d=6","-shortest",v],check=True); return v

def test_audio(video, tmp_path):
    import wave
    w = wave.open(n.extraer_audio(video, str(tmp_path/"a.wav"), 1, 3)); assert w.getframerate()==16000 and abs(w.getnframes()/16000-3)<.1
def test_cuadros(video):
    q = list(n.leer_cuadros(video, 2, 320, 180, 2, 3)); assert len(q)==6 and q[0][0]==2 and q[0][1].shape==(180,320,3)
def test_flag_muestra_donde_rompe(capsys):
    @n.paso
    def falla(): raise ValueError("x")
    with pytest.raises(ValueError): falla()
    assert "[ROTO]   falla" in capsys.readouterr().out
def test_trozos():
    t = n.armar_trozos([P(0,.5," Hola"),P(.5,1," Javier?"),P(1.1,1.5," Buenas"),P(3,3.5," tardes")]); assert list(t.txt)==["Hola Javier?","Buenas","tardes"]
def test_turnos():
    t = n.unir_turnos(pd.DataFrame([dict(ini=0,fin=1,quien="A",txt="a"),dict(ini=1.2,fin=2,quien="A",txt="b"),dict(ini=2,fin=3,quien="B",txt="c")]))
    assert list(t.txt)==["a b","c"]
def test_z_constante(): assert (n.z_propio([3,3,3])==0).all()

def escena():
    rng=np.random.default_rng(0); c=[]; tr=[]
    for p in "MR":
        for t in np.arange(0,600,.5): c.append(dict(t=t,quien=p,cara_neg=rng.normal(.2,.03)+(.5 if p=="M" and 300<=t<330 else 0)))
    for i in range(0,600,10):
        p="R" if (i//10)%3==2 else "M"; hot=p=="M" and 300<=i<330
        tr.append(dict(ini=i,fin=i+9,quien=p,txt="¿Qué pasó con este tema?" if p=="R" else "bla",volumen=rng.normal(-20,1)+8*hot,tono=rng.normal(140,5)+50*hot,texto_neg=rng.uniform(.2,.3)+.6*hot))
    c,tr=pd.DataFrame(c),pd.DataFrame(tr); return c,tr,n.serie_tension(c,tr,["M","R"],0,600)
def test_pico_plantado():
    _,_,s=escena(); p=n.picos(s,3); assert 295<=p[p.quien=="M"].iloc[0].t<=335
    m=s[(s.quien=="M")&s.t.between(303,327)].tension.mean(); r=s[(s.quien=="R")&s.t.between(303,327)].tension.mean(); assert m>90 and r<75
def test_acumulado_crece():
    s=escena()[2]; assert all(d.acumulado.is_monotonic_increasing for _,d in s.groupby("quien"))
def test_pregunta_mas_tensa():
    _,tr,s=escena(); q=n.medir_preguntas(n.unir_turnos(tr),s); assert 285<=q.iloc[0].t<300 and q.iloc[0].respondio=="M"
def test_preguntas_de_ambos():
    _,tr,s=escena(); tr["txt"]="¿Y vos qué pensás de eso?"; q=n.medir_preguntas(n.unir_turnos(tr),s); assert set(q.pregunto)=={"M","R"}
def test_exportar(tmp_path):
    f=n.exportar(str(tmp_path/"r.json"),serie=escena()[2]); assert len(json.load(open(f, encoding="utf-8"))["serie"])==1200
def test_ruido_no_parece_tension():
    s=escena()[2]; r=s[(s.quien=="R")].tension; assert (r>80).mean()<.02
def test_asigna_voces_y_caras():
    rng=np.random.default_rng(1); tr=[]
    for i in range(0,300,10): tr.append(dict(ini=i,fin=i+9,n=10,voz=(i//10)%2,voz_dudosa=False,txt="¿Qué?" if (i//10)%2 else "Bla."))
    tr=pd.DataFrame(tr); v=n.asignar_voces(tr); assert v=={1:"Rosemblat",0:"Milei"}
    tr["quien"]=tr.voz.map(v); c=[]
    for x in np.arange(0,300,.5):
        h=int(x//10)%2
        for k in (0,1): c.append(dict(t=x,cara=k,cara_dudosa=False,mov=rng.normal(5,1)+(4 if k!=h else 0)))  # caras cruzadas respecto de voces
    assert n.asignar_caras(pd.DataFrame(c),tr)=={0:"Rosemblat",1:"Milei"}
def test_tramo(): assert n.tramo("https://x/audio/1-100/1110322-1120254.mp3?a=1")==(1110.322,1120.254)
def test_linea():
    x,c=n.armar_linea([(1,2,np.ones(20000)),(2,3,np.ones(16000)*2)]); assert x[16000]==1 and x[32000]==2 and x[0]==0 and c==1
    assert n.armar_linea([(0,1,np.ones(16000)),(3,4,np.ones(16000))])[1]<.6
def test_partes():
    p=n.partes([dict(text="Pedro Rosemblat: Hola. Javier Milei: ¿Qué tal?",speaker="Pedro Rosemblat",ini=0,fin=5),dict(text="sigo yo",speaker="Javier Milei",ini=5,fin=9)])
    assert [(a,b) for a,b,_,_ in p]==[("Rosemblat","Hola."),("Milei","¿Qué tal?"),("Milei","sigo yo")]
def test_comparar():
    tr=pd.DataFrame([dict(ini=0,fin=1,n=3,quien="Milei",voz_dudosa=False),dict(ini=5,fin=6,n=1,quien="Milei",voz_dudosa=False)])
    assert n.comparar_voces(tr,[("Milei","a",0,2),("Rosemblat","b",5,7)])==.75
def test_sin_caras():
    _,tr,_=escena(); s=n.serie_tension(pd.DataFrame(columns=["t","quien","cara_neg"]),tr,["M","R"],0,600); assert 295<=n.picos(s,1).iloc[0].t<=335
def test_voces_desbalanceadas():
    rng=np.random.default_rng(2); cM,cR=rng.normal(size=32),rng.normal(size=32); E,tr,ref,real=[],[],[],[]
    for i in range(400):
        q="Rosemblat" if i%8==0 else "Milei"; real.append(q); E.append((cR if q=="Rosemblat" else cM)+rng.normal(size=32)*1.2)
        tr.append(dict(ini=i*5,fin=i*5+4,n=5)); ref.append((q if rng.random()>.1 else "Milei","x",i*5,i*5+5))   # 10% de etiquetas malas
    t,ac=n.voces_por_ejemplo(np.array(E),pd.DataFrame(tr),ref); assert (t.quien==real).mean()>.95
def test_reloj():
    t=n.a_reloj_video(pd.DataFrame([dict(ini=5,fin=6),dict(ini=12,fin=14)]),dict(audio=[0,10],hora=[0,15]),2); assert t.ini.tolist()==[7,19] and t.fin.tolist()==[8,21]
def test_reloj_conserva_duracion():
    # con cortes largos, una frase de 3 s tiene que seguir durando 3 s (antes el final se convertia dos veces)
    t=n.a_reloj_video(pd.DataFrame([dict(ini=12,fin=15),dict(ini=95,fin=98)]),dict(audio=[0,10,20,100],hora=[0,40,130,290]),1); assert (t.fin-t.ini).tolist()==[3,3] and t.ini.tolist()==[43,206]
def test_picos_solo_si_habla():
    s=pd.DataFrame(dict(quien="M",t=[1,100],tension=[99.,70.],cobertura=[0,.7])); assert n.picos(s).t.tolist()==[100]

def test_reloj_quita_ruido_y_respeta_cortes():
    # 40 fragmentos de 10 s, hora con ruido de +-4 s y un corte real de 90 s en el 20
    A=np.arange(40)*10.; real=np.where(np.arange(40)>=20,90,0); H=A+real+np.tile([0,4,-4,1,-1],8); t=n.a_reloj_video(pd.DataFrame(dict(ini=A+1,fin=A+9)),dict(audio=A,hora=H),0); e=(t.ini-(A+1)-real).abs(); assert e.max()<=4 and e.mean()<1.5,(e.max(),e.mean())

def test_intercambiar_nombres_conserva_resultados():
    _, trozos, _ = escena()
    vacio = pd.DataFrame(columns=["t", "quien", "cara_neg"])
    nombres = {"M": "R", "R": "M"}
    original = n.serie_tension(vacio, trozos, ["M", "R"], 0, 600)
    cambio = trozos.assign(quien=trozos.quien.map(nombres))
    nuevo = n.serie_tension(vacio, cambio, ["R", "M"], 0, 600)
    pd.testing.assert_frame_equal(original.assign(quien=original.quien.map(nombres)), nuevo)


def test_peso_facial_no_afecta_serie_sin_imagen(monkeypatch):
    _, trozos, _ = escena()
    vacio = pd.DataFrame(columns=["t", "quien", "cara_neg"])
    original = n.serie_tension(vacio, trozos, ["M", "R"], 0, 600)
    monkeypatch.setitem(n.PESOS, "cara_neg", 0)
    nuevo = n.serie_tension(vacio, trozos, ["M", "R"], 0, 600)
    pd.testing.assert_frame_equal(original, nuevo)
