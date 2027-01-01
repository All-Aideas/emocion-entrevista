# @funcion  Comparar voces con Chequeado
# @criterio El acierto se pesa por palabras y no cuenta ventanas con dos personas ni voces dudosas
# @riesgo   medio
# @archivos analisis/nucleo.py
import pandas as pd, nucleo
from test_nucleo import test_comparar

def test_no_cuenta_mezclas_ni_dudosas():
    t = pd.DataFrame([dict(ini=0, fin=1, n=3, quien="Milei", voz_dudosa=False), dict(ini=5, fin=6, n=9, quien="Rosemblat", voz_dudosa=False), dict(ini=8, fin=9, n=9, quien="Rosemblat", voz_dudosa=True)])
    ref = [("Milei", "a", 0, 2), ("Milei", "b", 5, 7), ("Rosemblat", "c", 5, 7), ("Milei", "d", 8, 10)]; assert nucleo.comparar_voces(t, ref) == 1
