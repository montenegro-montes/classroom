#!/usr/bin/env bash
# Prepara la carpeta del repositorio plantilla que usarán los alumnos.
#
#   bash herramientas/crear_plantilla.sh ~/Desktop/fia-practicas
#
# Copia los notebooks de Practicas/, el workflow de autocorrección,
# ALUMNO.txt y la guía del alumno (como README.md). Después solo hay que
# subir esa carpeta a GitHub (ver la guía del profesor).
set -euo pipefail

DESTINO="${1:?Uso: bash herramientas/crear_plantilla.sh CARPETA_DESTINO}"
AQUI="$(cd "$(dirname "$0")/.." && pwd)"
PRACTICAS="$AQUI/../Practicas"

if [ -e "$DESTINO" ]; then
  echo "La carpeta $DESTINO ya existe; elige otra." >&2
  exit 1
fi

mkdir -p "$DESTINO"
cp "$PRACTICAS"/*.ipynb "$DESTINO"/
cp -R "$AQUI/plantilla_alumno/.github" "$DESTINO"/
cp "$AQUI/plantilla_alumno/ALUMNO.txt" "$DESTINO"/
cp "$AQUI/GUIA_ALUMNO.md" "$DESTINO/README.md"
printf '.ipynb_checkpoints/\n__pycache__/\n.DS_Store\n' > "$DESTINO/.gitignore"

cd "$DESTINO"
git init -q -b main
git add -A
git commit -q -m "Plantilla de prácticas de Fundamentos de IA"
echo "Plantilla creada en $DESTINO"
ls -1 "$DESTINO"
