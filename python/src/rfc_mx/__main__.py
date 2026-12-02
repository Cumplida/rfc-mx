"""Línea de comandos: ``rfc-mx validar <RFC o CURP...> [--csv|--json] [--archivo lista.txt]``."""

from __future__ import annotations

import csv
import io
import json
import sys
from typing import List

from . import validar, validar_lista

AYUDA = """rfc-mx — valida RFC y CURP de México y dice por qué no son válidos.

Uso:
  rfc-mx validar <RFC o CURP> [más...]       valida uno o varios
  rfc-mx validar --archivo lista.txt         uno por renglón (también separados por coma)
  cat lista.txt | rfc-mx validar -           desde la entrada estándar

Opciones:
  --csv     salida en CSV (entrada,clase,valido,tipo,motivo)
  --json    salida en JSON
  --ayuda   esta ayuda

Código de salida: 0 si todos son válidos, 1 si alguno no lo es, 2 si el uso es incorrecto.
Nada sale de su computadora."""


_NOMBRES = {
    "fisica": "de persona física",
    "moral": "de persona moral",
    "generico_nacional": "genérico nacional",
    "generico_extranjero": "genérico extranjero",
}


def principal(argv: List[str]) -> int:
    args = argv[1:]
    if not args or any(a in ("--ayuda", "-h", "--help") for a in args):
        print(AYUDA)
        return 2 if not args else 0
    if args[0].lower() != "validar":
        print(f"Comando desconocido: «{args[0]}». Use «rfc-mx validar ...» o «rfc-mx --ayuda».", file=sys.stderr)
        return 2
    formato = "json" if "--json" in args else "csv" if "--csv" in args else "texto"
    entradas: List[str] = []
    sueltos: List[str] = []
    i = 1
    while i < len(args):
        a = args[i]
        if a in ("--json", "--csv"):
            pass
        elif a == "--archivo":
            i += 1
            if i >= len(args):
                print("Falta la ruta después de --archivo.", file=sys.stderr)
                return 2
            with open(args[i], encoding="utf-8") as f:
                entradas.append(f.read())
        elif a == "-":
            entradas.append(sys.stdin.read())
        else:
            sueltos.append(a)
        i += 1
    resultados = validar_lista("\n".join(entradas)) + [validar(x) for x in sueltos]
    if not resultados:
        print("No se recibió ningún RFC ni CURP.", file=sys.stderr)
        return 2
    if formato == "json":
        print(json.dumps(resultados, ensure_ascii=False, indent=2))
    elif formato == "csv":
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["entrada", "clase", "valido", "tipo", "motivo"])
        for r in resultados:
            tipo = r.get("tipo") or "" if r["clase"] == "rfc" else ""
            w.writerow([r["entrada"].strip(), r["clase"], "si" if r["valido"] else "no", tipo,
                        " ".join(e["mensaje"] for e in r["errores"])])
        sys.stdout.write(buf.getvalue())
    else:
        for r in resultados:
            quien = r["rfc"] if r["clase"] == "rfc" else r["curp"]
            que = ("RFC " + _NOMBRES.get(r["tipo"] or "", "")).strip() if r["clase"] == "rfc" else "CURP"
            print(f"{'VÁLIDO   ' if r['valido'] else 'NO VÁLIDO'}  {quien or '(vacío)'}  {que}")
            for e in r["errores"]:
                print(f"           - {e['mensaje']}")
            for a in r["advertencias"]:
                print(f"           · {a}")
    return 0 if all(r["valido"] for r in resultados) else 1


def main() -> None:
    sys.exit(principal(sys.argv))


if __name__ == "__main__":
    main()
