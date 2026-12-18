#!/usr/bin/env python3
"""Recoge los repositorios de prácticas de los alumnos (sin GitHub Classroom).

Necesita la herramienta `gh` con tu cuenta (una vez: `gh auth login`).

    # 1. Acepta las invitaciones de los alumnos a sus repositorios
    python herramientas/entregas.py aceptar

    # 2. Descarga (o actualiza) todos los repositorios en una carpeta
    python herramientas/entregas.py descargar entregas

    # 2b. Igual, pero dejando cada repositorio como estaba en la fecha límite
    python herramientas/entregas.py descargar entregas --fecha "2027-03-15 23:59"

Solo se tienen en cuenta los repositorios cuyo nombre empieza por
"fia-practicas" (cámbialo con --prefijo). Cada alumno queda en
entregas/<usuario_github>/ y su nombre (el que escribió en ALUMNO.txt) en
entregas/alumnos.csv.
"""

import argparse
import csv
import json
import os
import subprocess
import sys

PREFIJO = "fia-practicas"


def gh_api(ruta, metodo="GET"):
    r = subprocess.run(["gh", "api", "-X", metodo, ruta], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Error con gh api {ruta}: {r.stderr.strip()}\n¿Has hecho 'gh auth login'?")
    return json.loads(r.stdout) if r.stdout.strip() else None


def paginas(ruta):
    out, pagina = [], 1
    sep = "&" if "?" in ruta else "?"
    while True:
        datos = gh_api(f"{ruta}{sep}per_page=100&page={pagina}")
        if not datos:
            return out
        out.extend(datos)
        pagina += 1


def aceptar(prefijo):
    n = 0
    for inv in paginas("user/repository_invitations"):
        repo = inv["repository"]["full_name"]
        if inv["repository"]["name"].startswith(prefijo):
            gh_api(f"user/repository_invitations/{inv['id']}", "PATCH")
            print(f"Aceptada: {repo}")
            n += 1
        else:
            print(f"Ignorada (no empieza por {prefijo}): {repo}")
    print(f"{n} invitaciones aceptadas.")


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def descargar(carpeta, prefijo, fecha):
    os.makedirs(carpeta, exist_ok=True)
    repos = [r for r in paginas("user/repos?affiliation=collaborator")
             if r["name"].startswith(prefijo) and r["owner"]["login"] != _yo()]
    filas = []
    for r in sorted(repos, key=lambda r: r["owner"]["login"].lower()):
        login = r["owner"]["login"]
        destino = os.path.join(carpeta, login)
        if not os.path.isdir(os.path.join(destino, ".git")):
            res = subprocess.run(["gh", "repo", "clone", r["full_name"], destino, "--", "-q"],
                                 capture_output=True, text=True)
            if res.returncode != 0:
                print(f"  ✗ {login}: no se ha podido clonar ({res.stderr.strip()})")
                continue
        git("fetch", "-q", "origin", cwd=destino)
        rama = f"origin/{r['default_branch']}"
        commit = rama
        if fecha:
            c = git("rev-list", "-1", f"--before={fecha}", rama, cwd=destino).stdout.strip()
            if not c:
                print(f"  ✗ {login}: no tiene commits antes de {fecha}")
                continue
            commit = c
        git("checkout", "-q", "--detach", commit, cwd=destino)
        nombre = ""
        ruta_nombre = os.path.join(destino, "ALUMNO.txt")
        if os.path.exists(ruta_nombre):
            with open(ruta_nombre, encoding="utf-8") as fh:
                nombre = next((l.strip() for l in fh if l.strip() and not l.startswith("#")), "")
        if nombre == "Apellidos, Nombre":
            nombre = ""  # no lo ha rellenado
        filas.append([login, nombre, r["html_url"]])
        print(f"  ✓ {login:25s} {nombre}")

    with open(os.path.join(carpeta, "alumnos.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["usuario", "nombre", "repositorio"])
        w.writerows(filas)
    print(f"\n{len(filas)} repositorios en {carpeta}/ (lista en {carpeta}/alumnos.csv)")


_YO = None


def _yo():
    global _YO
    if _YO is None:
        _YO = gh_api("user")["login"]
    return _YO


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    a = sub.add_parser("aceptar", help="acepta las invitaciones a los repositorios de prácticas")
    a.add_argument("--prefijo", default=PREFIJO)
    d = sub.add_parser("descargar", help="clona o actualiza los repositorios de los alumnos")
    d.add_argument("carpeta")
    d.add_argument("--prefijo", default=PREFIJO)
    d.add_argument("--fecha", default=None, help='fecha límite, p. ej. "2027-03-15 23:59"')
    args = ap.parse_args()
    if args.orden == "aceptar":
        aceptar(args.prefijo)
    else:
        descargar(args.carpeta, args.prefijo, args.fecha)


if __name__ == "__main__":
    main()
