# @funcion  Medir preguntas
# @criterio Cada pregunta queda con la tensión del que responde, hasta la pregunta siguiente; sin respuesta no se cuenta
# @riesgo   alto
# @archivos analisis/nucleo.py
import nucleo
from test_nucleo import escena, test_pregunta_mas_tensa, test_preguntas_de_ambos

def test_sin_preguntas_da_tabla_vacia():
    tr, s = escena(); tr["txt"] = "nada para preguntar por ahora"; q = nucleo.medir_preguntas(nucleo.unir_turnos(tr), s); assert len(q) == 0 and "durante" in q

def test_pregunta_corta_no_cuenta():
    tr, s = escena(); tr["txt"] = "¿Qué?"; assert len(nucleo.medir_preguntas(nucleo.unir_turnos(tr), s)) == 0
