"""Arranque del modo prensa. El chequeo usa solo la biblioteca estándar."""
import argparse
import json
import sys
import webbrowser
from prensa.equipo import diagnostico, preparar
from prensa.flags import paso, flag


@paso
def iniciar():
    cli = argparse.ArgumentParser(description="Emoción entrevista · Modo prensa")
    cli.add_argument("--check", action="store_true", help="Comprobar el equipo sin descargar nada")
    cli.add_argument("--preparar", action="store_true", help="Preparar subtítulos y avisos de edad")
    cli.add_argument("--preparar-edad", action="store_true", help="Descargar y verificar solo la estimación de edad")
    cli.add_argument("--rapido", action="store_true", help="Sumar el modelo de subtítulos liviano para vivos, 490 MB")
    cli.add_argument("--texto", action="store_true", help="Descargar XLM-T opcional")
    cli.add_argument("--sin-abrir", action="store_true")
    cli.add_argument("--puerto",type=int,default=0)
    args = cli.parse_args()
    d = diagnostico()
    if args.check:
        print(json.dumps(d,indent=2,ensure_ascii=False))
        return 0 if d["listo"] else 3 if d["puede_iniciar"] else 2
    if not d["puede_iniciar"]:
        print("Revisá Python y los paquetes con --check.",", ".join(d["faltan"]+d["incompatibles"]))
        print("En el entorno virtual ejecutá python -m pip install -r requirements-prensa.txt")
        return 2
    if args.preparar or args.preparar_edad or args.texto or args.rapido:
        errores = 0
        tipos=["voz"] if args.preparar or args.rapido else []
        if args.preparar or args.preparar_edad:
            tipos.append("edad")
        if args.texto:
            tipos.append("texto")
        for tipo in tipos:
            try:
                preparar(tipo, rapido=args.rapido and tipo=="voz")
                print("Listo",tipo)
            except Exception as exc:
                flag(exc,"preparar "+tipo)
                print("No se pudo preparar",tipo,"· Revisá conexión, espacio y paquetes.")
                errores += 1
        return int(bool(errores))
    from prensa.servidor import servidor
    with servidor(args.puerto) as s:
        url=f"http://127.0.0.1:{s.server_port}/"
        print(f"Abrí {url}   ·   Ctrl+C para salir",flush=True)
        if not args.sin_abrir:
            webbrowser.open(url)
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            print("Servidor detenido.")
    return 0


if __name__=="__main__":
    sys.exit(iniciar())
