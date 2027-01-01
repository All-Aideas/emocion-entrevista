"""Perfiles ligeros y opción XLM-T local. Ningún nombre propio está precargado."""
import re
from collections import Counter
import numpy as np
from .flags import paso
from .voz import SR

# Palabras funcionales, expresiones a revisar, léxico positivo, negativo y negaciones.
PERFILES = {
    "es": ("el la los las y de del un una unos unas que en a con por para como pero es son se al lo le nos más ha su sus no si sí este esta hay fue muy yo mi eso vamos sobre entre ya también o",
           "eh|em|mmm|o sea|digamos|este eh|a ver|viste",
           "bueno buena bien mejor mejora éxito positivo positiva acuerdo favorable avance crece feliz excelente beneficios",
           "malo mala mal peor crisis fracaso negativo negativa pérdida pérdidas riesgo peligro problema problemas empeora grave",
           "no nunca sin"),
    "en": ("the a an to in from on as it of for or and our my that this with so by at what will we are is was be can not have you i there but about has been they their",
           "um|uh|erm|you know|i mean|hmm",
           "good great better success positive growth benefit benefits progress happy improvement excellent safe",
           "bad worse negative loss losses problem problems risk danger dangerous failure crisis serious poor",
           "no not never without"),
    "pt": ("o os a as e que de em um uma com para na no do da das dos se por é são como mais não eu ou foi este esta isso",
           "tipo|né|eh|então assim|quer dizer",
           "bom boa bem melhor sucesso positivo crescimento feliz excelente avanço",
           "ruim mal pior perda negativo crise perigo risco problema grave fracasso",
           "não nunca sem"),
    "fr": ("le la les un une et pour en ce cette de des du dans que qui à est au ou avec ne pas nous on je plus il sur",
           "euh|ben|en fait|tu sais",
           "bon bonne bien mieux succès positif progrès excellent heureux",
           "mauvais mal pire crise perte risque danger problème grave échec",
           "pas jamais sans"),
    "it": ("il lo la le i gli di del della da un una per e che in con è si a come non o al nel più questo sono",
           "ehm|cioè|diciamo|allora",
           "buono buona bene meglio successo positivo crescita felice ottimo",
           "male peggio crisi perdita rischio pericolo problema grave fallimento",
           "non mai senza"),
    "de": ("der die das den des dem ein eine von zu und für oder in an im ist sind mit auf wir sich es ich nicht auch als dass so war über",
           "ähm|äh|also|ich meine",
           "gut gute besser erfolg positiv fortschritt glücklich ausgezeichnet",
           "schlecht schlechter krise verlust risiko gefahr problem schlimm negativ",
           "nicht nie kein ohne")
}
MODELO_TEXTO = "cardiffnlp/twitter-xlm-roberta-base-sentiment"
PALABRA = r"[^\W\d_]+(?:['’][^\W\d_]+)?"


@paso
def analizar(texto, idioma):
    stop, expresiones, *_ = PERFILES.get(idioma, ("", ""))
    vacias = set(stop.split())
    frases = sorted(expresiones.split("|"), key=len, reverse=True) if expresiones else []
    palabras, pares, rep, muletillas = (Counter() for _ in range(4))
    for frase in re.split(r"[.?!…,;:\n]", texto.casefold()):
        tokens = re.findall(PALABRA, frase)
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
            if t in vacias or len(t) < 2:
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
    _, _, pos, neg, negadores = PERFILES[idioma]
    votos = []
    for parte in re.split(r"[.,!?;:]", texto.casefold()):
        palabras = re.findall(PALABRA, parte)
        for i, palabra in enumerate(palabras):
            valor = int(palabra in pos.split()) - int(palabra in neg.split())
            if valor:
                invertir = any(t in negadores.split() for t in palabras[max(0,i-3):i])
                votos.append(-valor if invertir else valor)
    if not votos:
        return None
    return dict(clase="pos" if sum(votos)>0 else "neg" if sum(votos)<0 else "neu",
                metodo="lexico-v1", coincidencias=len(votos))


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
                                  texto=txt, idioma=lang, resumen=analizar(txt,lang),
                                  polaridad=polaridad(txt,lang,clasificador)))
    return resultado
