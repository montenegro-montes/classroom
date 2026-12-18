#!/usr/bin/env python3
"""Corrige de golpe todas las entregas de una práctica y propone a quién
llamar a la defensa oral.

Uso:
    python herramientas/corregir_entregas.py 4.1 CARPETA [--muestra 4] [--salida notas_4.1.csv]

CARPETA puede contener:
  - una subcarpeta por alumno con su repositorio (lo que descarga
    herramientas/descargar_entregas.py), con el notebook dentro; o
  - un notebook por alumno (p. ej. recibidos por correo); el nombre del
    fichero se usa como nombre del alumno.

Genera un CSV con los puntos de cada ejercicio y la nota sobre 10, y una
columna "defensa" que marca:
  - azar:        elegido al azar (--muestra alumnos);
  - copia(...):  su código es idéntico al de otro alumno (sin contar
                 comentarios ni espacios);
  - sin ejecutar: nota alta pero el notebook no tiene ninguna celda ejecutada;
  - error:       los tests no han podido ejecutarse.
"""

import argparse
import csv
import hashlib
import json
import os
import random
import re
import sys

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AQUI)

from fia_autograder import buscar_notebook as _buscar  # noqa: E402
from fia_autograder.nota import evaluar  # noqa: E402
from fia_autograder.puntos import leer_patron, leer_puntos  # noqa: E402


def _nombres(carpeta):
    """Nombres reales de alumnos.csv (lo crea herramientas/entregas.py)."""
    ruta = os.path.join(carpeta, "alumnos.csv")
    if not os.path.exists(ruta):
        return {}
    with open(ruta, encoding="utf-8") as fh:
        return {f["usuario"]: f["nombre"] for f in csv.DictReader(fh) if f.get("nombre")}


def entregas(carpeta):
    """Devuelve [(alumno, ruta_notebook_o_carpeta, es_fichero)]."""
    nombres = _nombres(carpeta)
    out = []
    for nombre in sorted(os.listdir(carpeta)):
        ruta = os.path.join(carpeta, nombre)
        if nombre.startswith("."):
            continue
        if os.path.isdir(ruta):
            alumno = f"{nombres[nombre]} ({nombre})" if nombre in nombres else nombre
            out.append((alumno, ruta, False))
        elif nombre.endswith(".ipynb"):
            out.append((os.path.splitext(nombre)[0], ruta, True))
    return out


def corregir(practica, ruta, es_fichero):
    res = evaluar(practica, notebook=ruta if es_fichero else None, raiz=None if es_fichero else ruta)
    if res is None:
        return None
    return {t: ok for t, (ok, _p, _m, _msg) in res.items()}


def buscar_notebook(practica, ruta, es_fichero):
    if es_fichero:
        return ruta
    try:
        return _buscar(leer_patron(practica), ruta)
    except FileNotFoundError:
        return None


def huella_codigo(nb_ruta):
    """Hash del código del notebook sin comentarios ni espacios: detecta copias literales."""
    with open(nb_ruta, encoding="utf-8") as fh:
        nb = json.load(fh)
    trozos = []
    for c in nb.get("cells", []):
        if c.get("cell_type") == "code":
            s = "".join(c.get("source", []))
            s = re.sub(r"#.*", "", s)
            s = re.sub(r"\s+", "", s)
            trozos.append(s)
    return hashlib.sha1("".join(trozos).encode()).hexdigest()


def ejecutado(nb_ruta):
    with open(nb_ruta, encoding="utf-8") as fh:
        nb = json.load(fh)
    return any(c.get("execution_count") for c in nb.get("cells", []) if c.get("cell_type") == "code")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("practica", help="2.1, 2.2, 3.1, 4.1, 5.1, 6.1 o 6.2")
    ap.add_argument("carpeta")
    ap.add_argument("--muestra", type=int, default=4, help="alumnos al azar para la defensa oral")
    ap.add_argument("--semilla", type=int, default=None)
    ap.add_argument("--salida", default=None)
    a = ap.parse_args()

    puntos = leer_puntos(a.practica)
    tests = list(puntos)
    filas = []
    for alumno, ruta, es_fichero in entregas(a.carpeta):
        print(f"Corrigiendo {alumno}...", file=sys.stderr)
        res = corregir(a.practica, ruta, es_fichero)
        nb_ruta = buscar_notebook(a.practica, ruta, es_fichero)
        fila = {"alumno": alumno, "defensa": []}
        if res is None or nb_ruta is None:
            fila.update({t: 0 for t in tests})
            fila["nota"] = 0
            fila["defensa"].append("error" if nb_ruta else "sin notebook")
        else:
            for t in tests:
                fila[t] = puntos[t] if res.get(t) else 0
            fila["nota"] = round(sum(fila[t] for t in tests), 2)
            if fila["nota"] > 0:  # los notebooks sin tocar son todos iguales
                fila["_huella"] = huella_codigo(nb_ruta)
            if fila["nota"] >= 7 and not ejecutado(nb_ruta):
                fila["defensa"].append("sin ejecutar")
        filas.append(fila)

    por_huella = {}
    for f in filas:
        if "_huella" in f:
            por_huella.setdefault(f["_huella"], []).append(f["alumno"])
    for f in filas:
        iguales = [x for x in por_huella.get(f.get("_huella"), []) if x != f["alumno"]]
        if iguales:
            f["defensa"].append("copia(" + "/".join(iguales) + ")")

    rnd = random.Random(a.semilla)
    for f in rnd.sample(filas, min(a.muestra, len(filas))):
        f["defensa"].append("azar")

    salida = a.salida or f"notas_{a.practica}.csv"
    with open(salida, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["alumno", *tests, "nota", "defensa"])
        for f in filas:
            w.writerow([f["alumno"], *[f[t] for t in tests], f["nota"], "; ".join(f["defensa"])])

    print(f"\nNotas guardadas en {salida}")
    llamados = [f for f in filas if f["defensa"]]
    print(f"\nA la defensa oral ({len(llamados)}):")
    for f in llamados:
        print(f"  {f['alumno']:30s} nota {f['nota']:>5}  {'; '.join(f['defensa'])}")


if __name__ == "__main__":
    main()
