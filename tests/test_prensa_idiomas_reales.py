# @funcion Contracciones, elisiones y otros alfabetos
# @criterio Una negación contraída invierte la polaridad, los artículos pegados no cuentan como tema y un idioma sin espacios no se cuenta mal
# @riesgo alto
# @archivos prensa/idioma.py
import pytest
from prensa.idioma import analizar, polaridad

@pytest.mark.parametrize("lang,frase,clase",[
    ("en","This isn't good","neg"),("en","This isn’t good","neg"),("en","We don't have a problem","pos"),
    ("en","It cannot be worse","pos"),("fr","Ce n'est pas bon","neg"),("fr","Il n'y a aucun problème","pos"),
    ("de","Wir haben keine Probleme","pos"),("de","Ein gutes Ergebnis","pos"),("it","Non c'è nessun problema","pos"),
    ("pt","Não temos nenhum problema","pos"),("es","No hay ningún problema","pos"),("es","Un buen acuerdo","pos"),
    ("es","No solo es bueno","pos"),("en","Not only good","pos")])
def test_negaciones(lang,frase,clase):
    assert polaridad(frase,lang,None)["clase"]==clase

@pytest.mark.parametrize("lang,saludo",[("es","Buenas tardes a todos"),("en","Good afternoon everyone"),
    ("pt","Boa noite a todos"),("fr","Bonne journée"),("it","Buona sera a tutti"),("de","Guten Tag, guten Morgen")])
def test_un_saludo_no_es_una_opinion(lang,saludo):
    assert polaridad(saludo,lang,None) is None

@pytest.mark.parametrize("lang,frase,temas",[
    ("fr","C'est l'eau, d'eau. J'ai dit qu'il n'y a pas d'eau",{"eau":3}),
    ("it","L'acqua, dell'acqua, c'è",{"acqua":2}),
    ("en","It's water, that's what we're doing, don't",{"water":1}),
    ("en","The city's water",{"city":1,"water":1}),
    ("pt","Um copo d'água",{"copo":1,"água":1}),
    ("es","Porque cuando tenemos que hacer todo esto está el agua",{"agua":1})])
def test_temas_sin_palabras_de_relleno(lang,frase,temas):
    assert analizar(frase,lang)["palabras"]==temas

def test_otros_alfabetos():
    assert analizar("पानी की समस्या","hi")["palabras"]["समस्या"]==1
    assert analizar("مشكلة المياه","ar")["palabras"]["المياه"]==1
    assert analizar("man\u0303ana","es")["palabras"]=={"mañana":1}
    assert analizar("Straße","de")["palabras"]=={"straße":1}
    for lang,frase in (("zh","水质问题很严重"),("ja","水の品質"),("th","คุณภาพน้ำ")):
        assert analizar(frase,lang)["palabras"]=={}
