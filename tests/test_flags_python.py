# @funcion  Flags de Python
# @criterio Cada paso dice cuando empieza, cuando termina bien y donde se rompe, sin tapar el error
# @riesgo   alto
# @archivos analisis/nucleo.py, analisis/test_nucleo.py
from nucleo import paso
from test_nucleo import test_flag_muestra_donde_rompe

def test_flag_de_paso_correcto(capsys):
    @paso
    def suma(a, b=1): "doc"; return a + b
    assert suma(2, b=3) == 5 and suma.__name__ == "suma"
    out = capsys.readouterr().out; assert "[INICIO] suma" in out and "[OK]     suma" in out and "[ROTO]" not in out
