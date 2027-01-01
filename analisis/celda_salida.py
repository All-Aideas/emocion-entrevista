@paso
def calcular_resultado():
    serie = serie_tension(trozos, ["Milei", "Rosemblat"], T0, meta[-1]["fin"])
    turnos = unir_turnos(trozos); pic = picos(serie, 12); preg = medir_preguntas(turnos, serie)
    assert serie.tension.dropna().between(0, 100).all() and set(turnos.quien) == {"Milei", "Rosemblat"}, "QA: resultado inválido"
    exportar("resultado.json", serie=serie[["t", "quien", "tension", "acumulado", "volumen", "tono", "voz_activacion", "voz_neg", "texto_neg"]], turnos=turnos, picos=pic, preguntas=preg,
             trozos=trozos[["ini", "fin", "quien", "voz_dudosa", "volumen", "tono", "ritmo", "voz_activacion", "voz_neg", "texto_neg", "txt"]], referencia=pd.DataFrame(ref, columns=["quien", "txt", "ini", "fin"]),
             control=pd.DataFrame([dict(**acierto, cobertura=cob, T0=T0)]), reloj=pd.DataFrame(dict(audio=[m["ini"] for m in meta], hora=ref_yt)))
    return serie, turnos, pic, preg
serie, turnos, pic, preg = calcular_resultado()
print(pic.to_string()); print(preg.head(8)[["t", "pregunto", "cambio"]].to_string())
print("[OK] resultado.json", os.path.getsize("resultado.json") // 1000, "KB")
try:
    from google.colab import files; files.download("resultado.json")
except Exception as e: print("Descargalo desde el panel Archivos:", e)
