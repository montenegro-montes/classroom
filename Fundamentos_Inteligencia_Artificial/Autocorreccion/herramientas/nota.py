#!/usr/bin/env python3
"""Nota de una práctica (o de todas) para el alumno.

    python nota.py 4.1                 # busca el notebook de la 4.1 en la carpeta actual
    python nota.py 4.1 mi_notebook.ipynb
    python nota.py todas
    python nota.py todas --publico     # como lo ve el alumno (sin pistas de más)

En GitHub Actions escribe además la tabla en el resumen de la ejecución.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fia_autograder.cargar import buscar_notebook  # noqa: E402
from fia_autograder.nota import evaluar, nota  # noqa: E402
from fia_autograder.puntos import PRACTICAS, leer_patron, leer_publico  # noqa: E402


def _titulo(practica):
    return practica[:-1] + " (mejorada)" if practica.endswith("m") else practica


def informe(practica, notebook=None, raiz=None, publico=False):
    """Tabla en Markdown. Con publico=True usa las etiquetas para alumnos y
    oculta los mensajes que darían la solución."""
    if notebook is None:
        try:
            notebook = buscar_notebook(leer_patron(practica), raiz)
        except FileNotFoundError:
            return None, f"### Práctica {_titulo(practica)}\n\nNo encuentro el notebook de esta práctica.\n"
    res = evaluar(practica, notebook=notebook, raiz=raiz)
    if res is None:
        return 0, f"### Práctica {_titulo(practica)}\n\nNo se han podido ejecutar los tests (¿bucle infinito?).\n"
    lineas = [f"### Práctica {_titulo(practica)}: {nota(res)} / 10", "", "| | Ejercicio | Puntos | Qué falla |", "|---|---|---|---|"]
    etiquetas, sin_mensaje = leer_publico(practica) if publico else ({}, set())
    for test, (ok, p, pmax, msg) in res.items():
        nombre = etiquetas.get(test) or test.removeprefix("test_").replace("_", " ")
        if test in sin_mensaje:
            msg = "no funciona como debería"
        lineas.append(f"| {'✅' if ok else '❌'} | {nombre} | {p:g} / {pmax:g} | {msg.replace('|', '/') if not ok else ''} |")
    return nota(res), "\n".join(lineas) + "\n"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    args = [a for a in sys.argv[1:] if a != "--publico"]
    publico = "--publico" in sys.argv
    cual = args[0]
    notebook = args[1] if len(args) > 1 else None
    raiz = os.environ.get("RAIZ_ENTREGA") or os.getcwd()
    practicas = PRACTICAS if cual == "todas" else [cual]
    textos = []
    for p in practicas:
        n, texto = informe(p, notebook if cual != "todas" else None, raiz, publico)
        if cual == "todas" and n is None:
            continue  # práctica aún no subida
        textos.append(texto)
    salida = "\n".join(textos) if textos else "No encuentro ningún notebook de prácticas.\n"
    print(salida)
    resumen = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumen:
        with open(resumen, "a", encoding="utf-8") as fh:
            fh.write("## Autocorrección de prácticas de FIA\n\n" + salida)


if __name__ == "__main__":
    main()
