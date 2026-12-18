#!/usr/bin/env python3
"""Resumen del trabajo de cada alumno a partir del historial de git.

Uso:
    python herramientas/seguimiento_commits.py CARPETA --entrega "2027-03-15 23:59" [--salida seguimiento.csv]

CARPETA contiene un repositorio por alumno (lo que descarga
herramientas/entregas.py). Se cuentan todos los commits, también los
posteriores a la fecha límite aunque la carpeta esté en la versión de esa fecha. Para cada uno saca: número de commits,
días distintos con commits, fecha del primero y del último, y qué parte de
los commits se hizo en las últimas 24 horas antes de la entrega. Un alumno
con todo concentrado al final es buen candidato para la defensa oral.
"""

import argparse
import csv
import os
import subprocess
from datetime import datetime, timedelta


def commits(repo):
    r = subprocess.run(["git", "-C", repo, "log", "--all", "--format=%an|%s|%aI"], capture_output=True, text=True)
    if r.returncode != 0:
        return []
    out = []
    for linea in r.stdout.splitlines():
        autor, _, resto = linea.partition("|")
        asunto, fecha = resto.rsplit("|", 1)
        if autor.endswith("[bot]") or asunto == "Initial commit":
            continue  # el commit que crea GitHub al usar la plantilla
        out.append(datetime.fromisoformat(fecha))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("carpeta")
    ap.add_argument("--entrega", required=True, help='fecha límite, p. ej. "2027-03-15 23:59" (hora local)')
    ap.add_argument("--salida", default="seguimiento.csv")
    a = ap.parse_args()

    limite = datetime.fromisoformat(a.entrega).astimezone()
    filas = []
    for nombre in sorted(os.listdir(a.carpeta)):
        repo = os.path.join(a.carpeta, nombre)
        if not os.path.isdir(os.path.join(repo, ".git")):
            continue
        fechas = commits(repo)
        if not fechas:
            filas.append([nombre, 0, 0, "", "", "", "sin commits"])
            continue
        dias = {f.astimezone().date() for f in fechas}
        ultimas = sum(1 for f in fechas if limite - timedelta(hours=24) <= f <= limite)
        tarde = sum(1 for f in fechas if f > limite)
        pct = round(100 * ultimas / len(fechas))
        aviso = []
        if len(fechas) >= 1 and pct >= 80:
            aviso.append("todo al final")
        if len(dias) == 1:
            aviso.append("un solo día")
        if tarde:
            aviso.append(f"{tarde} commits fuera de plazo")
        filas.append([nombre, len(fechas), len(dias), min(fechas).astimezone().strftime("%Y-%m-%d %H:%M"),
                      max(fechas).astimezone().strftime("%Y-%m-%d %H:%M"), pct, "; ".join(aviso)])

    with open(a.salida, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["alumno", "commits", "dias_con_commits", "primer_commit", "ultimo_commit",
                    "%_ultimas_24h", "aviso"])
        w.writerows(filas)
    print(f"Guardado en {a.salida}")
    for f in filas:
        if f[-1]:
            print(f"  {f[0]:30s} {f[-1]}")


if __name__ == "__main__":
    main()
