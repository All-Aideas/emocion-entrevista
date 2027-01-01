"""Perfiles ligeros y opción XLM-T local. Ningún nombre propio está precargado."""
import re
import unicodedata
from collections import Counter
import numpy as np
from .flags import paso
from .voz import SR

# Palabras funcionales, expresiones a revisar, léxico positivo, negativo y negaciones.
# Las listas llevan las formas flexionadas a la vista para poder auditarlas.
PERFILES = {
    "es": ("el la los las y de del un una unos unas que en a con por para como pero es son se al lo le les nos más ha su sus no si sí "
           "este esta estos estas esto ese esa esos esas eso hay fue muy yo mi mis eso vamos sobre entre ya también o u e ni me te tu "
           "porque cuando donde quien quién qué cómo todo toda todos todas tenemos tiene tienen tener tengo hacer hace hacen está están "
           "estamos estoy ser era eran sido han he hemos había va van voy ir muy tan hasta desde sin nada algo así entonces ahora aquí acá "
           "allí ahí él ella ellos ellas nosotros usted ustedes cada otro otra otros otras puede pueden poder vez solo sólo nunca",
           "eh|em|mmm|o sea|digamos|a ver|viste",
           "bueno buena buenos buenas buen bien mejor mejores mejora mejoras éxito éxitos positivo positiva positivos positivas acuerdo "
           "acuerdos favorable favorables avance avances crece feliz felices excelente excelentes beneficio beneficios",
           "malo mala malos malas mal peor peores crisis fracaso fracasos negativo negativa negativos negativas pérdida pérdidas riesgo "
           "riesgos peligro peligros problema problemas empeora grave graves",
           "no nunca sin ni jamás tampoco ningún ninguna ninguno"),
    "en": ("the a an to in from on as it of for or and our my your his her its that this these those with so by at what which who when "
           "where why how will would could should can may might we are is was were be been being am do does did done doing not no have has had "
           "having you i he she they them him us me there here but if then than about their just because also all any some more most very "
           "into out up down over cannot let get got going go",
           "um|uh|erm|you know|i mean|hmm",
           "good great better best success successful positive growth benefit benefits progress happy improvement improvements excellent safe",
           "bad worse worst negative loss losses problem problems risk risks danger dangers dangerous failure failures crisis crises serious poor",
           "no not never without nor cannot neither"),
    "pt": ("o os a as e que de em um uma uns umas com para pra na no nas nos do da dos das se por pelo pela é são como mais não eu ou foi "
           "este esta isso isto esse essa ao aos à às ele ela eles elas nós você vocês está estão estamos tem têm temos ter fazer faz "
           "fazendo porque quando onde quem qual também já muito todo toda todos todas seu sua seus suas meu minha gente ser era há vai "
           "vão vamos sem nem mas até só",
           "tipo|né|eh|então assim|quer dizer",
           "bom boa bons boas bem melhor melhores sucesso positivo positiva positivos positivas crescimento feliz felizes excelente excelentes avanço avanços",
           "ruim ruins mal mau má pior piores perda perdas negativo negativa crise crises perigo perigos risco riscos problema problemas grave graves fracasso",
           "não nunca sem nem jamais nenhum nenhuma"),
    "fr": ("le la les un une et pour en ce cet cette ces de des du dans que qui quoi à est au aux ou où avec ne pas nous on je tu il elle "
           "ils elles vous plus sur y a ai as ont avons avez sont sommes être avoir fait faire dit dire mais si par se sa son ses mon ma "
           "mes leur leurs notre nos votre vos comme tout tous toute toutes très aussi bien quand parce été était sans même",
           "euh|ben|en fait|tu sais",
           "bon bonne bons bonnes bien mieux meilleur meilleure meilleurs meilleures succès positif positive positifs positives progrès excellent excellente heureux heureuse",
           "mauvais mauvaise mauvaises mal pire crise crises perte pertes risque risques danger dangers problème problèmes grave graves échec échecs",
           "pas jamais sans aucun aucune ni"),
    "it": ("il lo la le i gli di del dello della dei degli delle da dal dalla un uno una per e ed che chi in nel nella con è sono sei siamo "
           "era si se a al alla ai come non o più questo questa questi queste quello quella ha ho hanno abbiamo c'è ci mi ti vi ma anche "
           "su sul sulla molto tutto tutti tutta tutte io tu lui lei noi voi loro fare fa quando dove perché nessun nessuna senza",
           "ehm|cioè|diciamo|allora",
           "buono buona buoni buone buon bene meglio migliore migliori successo successi positivo positiva positivi positive crescita felice felici ottimo ottima",
           "male cattivo cattiva peggio peggiore crisi perdita perdite rischio rischi pericolo pericoli problema problemi grave gravi fallimento",
           "non mai senza né nessun nessuno nessuna"),
    "de": ("der die das den des dem ein eine einen einem einer eines von vom zu zum zur und für oder in im an am ist sind war waren wird "
           "werden mit auf wir sie er es ich ihr du sich uns nicht kein keine keinen auch als dass so über haben hat habe hatte sein aber "
           "wenn wie was wer wo bei nach aus um noch nur schon sehr mehr alle alles diese dieser dieses man kann können muss müssen",
           "ähm|äh|also|ich meine",
           "gut gute guter gutes guten gutem besser bessere besseren beste besten erfolg erfolge positiv positive positiven fortschritt fortschritte glücklich ausgezeichnet",
           "schlecht schlechte schlechten schlechter krise krisen verlust verluste risiko risiken gefahr gefahren problem probleme problemen schlimm schlimme negativ negative",
           "nicht nie niemals ohne kein keine keinen keinem keiner keines")
}
# Un saludo usa «buenas» o «good» sin opinar.
SALUDOS = {
    "es":r"\bbuen(?:os|as)? (?:días?|tardes?|noches?)\b", "en":r"\bgood (?:morning|afternoon|evening|night|day)\b",
    "pt":r"\b(?:bom dia|boa (?:tarde|noite))\b", "fr":r"\bbon(?:ne)? (?:jour|journée|soir|soirée|nuit)\b",
    "it":r"\bbuon(?:a|o)? (?:giorno|sera|serata|notte|pomeriggio)\b", "de":r"\bguten? (?:tag|morgen|abend|nacht)\b"
}
# «No solo es bueno» suma. No invierte.
SOLO = {"solo","sólo","solamente","only","just","só","somente","apenas","seulement","soltanto","nur"}
ELISION = {"fr":{"l","d","c","j","m","t","s","n","qu","jusqu","lorsqu","puisqu"},
           "it":{"l","d","c","s","m","t","v","n","un","dell","all","dall","nell","sull","quell","quest"},"pt":{"d"}}
SIN_ESPACIOS = {"zh","yue","ja","th","lo","km","my","bo"}
MODELO_TEXTO = "cardiffnlp/twitter-xlm-roberta-base-sentiment"


def normal(texto):
    """Une acentos sueltos e iguala apóstrofos. lower() conserva la ß, casefold() no."""
    return unicodedata.normalize("NFC",texto).lower().replace("’","'")


def enteras(frase):
    """Palabras escritas, con sus marcas combinantes. Sin ellas el hindi se parte en letras."""
    salida, w = [], ""
    for i,ch in enumerate(frase+" "):
        cat = unicodedata.category(ch)
        if cat[0]=="L" or (w and (cat[0]=="M" or ch in "\u200c\u200d")):
            w += ch
        elif ch=="'" and w and "'" not in w and frase[i+1:i+2].isalpha():
            w += ch
        elif w:
            salida.append(w)
            w = ""
    return salida


def separar(frase, idioma):
    """Quita lo que va pegado a la palabra. Los restos quedan con apóstrofo para reconocerlos."""
    salida = []
    for w in enteras(frase):
        antes, ap, resto = w.partition("'")
        if ap and antes in ELISION.get(idioma,()):
            salida += [antes+"'",resto]
        elif ap and idioma=="en" and resto in ("s","re","ll","ve","d","m"):
            salida += [antes,"'"+resto]
        else:
            salida.append(w)
    return salida


def negada(previas, negadores):
    for i,t in enumerate(previas):
        if (t in negadores or t.endswith("n't")) and not SOLO.intersection(previas[i+1:i+2]):
            return True
    return False


@paso
def ritmo(texto, idioma, segundos):
    """Palabras por minuto. Solo se compara con el mismo idioma: cada lengua arma palabras de otro largo."""
    n = len(enteras(normal(texto)))
    if idioma in SIN_ESPACIOS or n<5 or segundos<2.5:
        return None
    return round(60*n/segundos)


@paso
def analizar(texto, idioma):
    stop, expresiones, *_ = PERFILES.get(idioma, ("", ""))
    vacias = set(stop.split())
    frases = sorted(expresiones.split("|"), key=len, reverse=True) if expresiones else []
    palabras, pares, rep, muletillas = (Counter() for _ in range(4))
    # Sin espacios entre palabras, contar frases enteras como temas engaña.
    for frase in [] if idioma in SIN_ESPACIOS else re.split(r"[.?!…,;:\n।؟،。]", normal(texto)):
        tokens = separar(frase, idioma)
        anterior = None
        for a, b in zip(tokens, tokens[1:]):
            if a == b:
                rep[a] += 1
        i = 0
        while i < len(tokens):
            t = tokens[i]
            exp = next((e for e in frases if tokens[i:i+len(e.split())] == e.split()), None)
            if exp:
                muletillas[exp] += 1
                i += len(exp.split())
                anterior = None
                continue
            if t.startswith("'"):
                pass
            elif t in vacias or len(t) < 2 or t.endswith(("'","n't")):
                anterior = None
            else:
                palabras[t] += 1
                if anterior and anterior != t:
                    pares[anterior+" "+t] += 1
                anterior = t
            i += 1
    return dict(palabras=palabras, pares=pares, repetidas=rep, muletillas=muletillas)


@paso
def polaridad(texto, idioma, clasificador):
    if idioma not in PERFILES:
        return None
    if clasificador is not None:
        r = clasificador(texto)[0]
        label = r["label"].lower()
        clase = {"negative":"neg","positive":"pos","neutral":"neu",
                 "label_0":"neg","label_1":"neu","label_2":"pos"}[label]
        return dict(clase=clase, metodo=MODELO_TEXTO, puntaje=round(float(r["score"]),4))
    pos, neg, negadores = (set(v.split()) for v in PERFILES[idioma][2:])
    votos = []
    for parte in re.split(r"[.,!?;:]", re.sub(SALUDOS[idioma]," ",normal(texto))):
        palabras = separar(parte, idioma)
        for i, palabra in enumerate(palabras):
            valor = int(palabra in pos) - int(palabra in neg)
            if valor:
                votos.append(-valor if negada(palabras[max(0,i-3):i],negadores) else valor)
    if not votos:
        return None
    return dict(clase="pos" if sum(votos)>0 else "neg" if sum(votos)<0 else "neu",
                metodo="lexico-v2", coincidencias=len(votos))


@paso
def transcribir(modelo, pcm, idioma, glosario, inicio, clasificador=None):
    x = np.asarray(pcm, dtype=np.float32)
    if idioma not in (*PERFILES, "auto") or len(glosario)>240 or inicio<0 or not np.isfinite(inicio):
        raise ValueError("Perfil inválido")
    if x.ndim!=1 or not 0<len(x)<=SR*15 or not np.isfinite(x).all() or abs(x).max()>1:
        raise ValueError("Audio inválido")
    if np.max(abs(x))<.001:
        return []
    segmentos, info = modelo.transcribe(
        x, language=None if idioma=="auto" else idioma, initial_prompt=glosario.strip() or None,
        beam_size=1, vad_filter=True, condition_on_previous_text=False, task="transcribe")
    lang = info.language if idioma=="auto" else idioma
    resultado = []
    for s in segmentos:
        txt = s.text.strip()
        ini = max(0,s.start)
        fin = min(s.end,len(x)/SR)
        if txt and fin-ini>=.001:
            resultado.append(dict(inicio=round(inicio+ini,3), fin=round(inicio+fin,3),
                                  texto=txt, idioma=lang, ritmo=ritmo(txt,lang,fin-ini), resumen=analizar(txt,lang),
                                  polaridad=polaridad(txt,lang,clasificador)))
    return resultado
