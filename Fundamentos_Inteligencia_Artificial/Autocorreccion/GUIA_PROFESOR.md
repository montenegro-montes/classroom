# Guía para el profesor: autocorrección sin GitHub Classroom

GitHub Classroom ya no existe (se retiró el 28 de agosto de 2026), así que el
montaje es con GitHub normal y unos scripts:

- Hay **un repositorio plantilla público** con los notebooks.
- Cada alumno crea **su repositorio privado** a partir de la plantilla y te
  añade como colaborador.
- En cada push, **GitHub Actions** corrige y enseña la nota al alumno.
- Tú **descargas todos los repositorios** con un script y sacas las notas, la
  lista para la defensa oral y el seguimiento por commits.

Todo es gratis: los alumnos usan sus propios minutos de GitHub Actions
(2000 al mes en cuentas gratuitas; cada corrección gasta 1 o 2).

## Preparación (una vez por curso, unos 15 minutos)

1. Instala la herramienta de GitHub, entra con tu cuenta y descarga este
   repositorio:
   ```bash
   brew install gh
   gh auth login
   gh repo clone montenegro-montes/classroom ~/Desktop/classroom
   cd ~/Desktop/classroom/Fundamentos_Inteligencia_Artificial/Autocorreccion
   pip3 install -r requirements.txt
   ```
2. Crea la carpeta de la plantilla:
   ```bash
   bash herramientas/crear_plantilla.sh ~/Desktop/fia-practicas
   ```
3. Súbela a GitHub como repositorio **público** y márcala como plantilla:
   ```bash
   cd ~/Desktop/fia-practicas
   gh repo create fia-practicas --public --source . --push
   gh api -X PATCH repos/montenegro-montes/fia-practicas -F is_template=true
   ```
4. Da a los alumnos el enlace `https://github.com/montenegro-montes/fia-practicas`
   y el fichero `GUIA_ALUMNO.md` (es el README de la plantilla, así que ya lo
   ven al abrir el enlace).

Los tests no están en la plantilla: el workflow los descarga de este
repositorio (`montenegro-montes/classroom`, rama `main`) cada vez que se
ejecuta, así que antes de repartir la plantilla hay que fusionar el PR. Como el
repositorio es público, un alumno que los busque puede leerlos. Si cambias un test, se aplica a todos los alumnos desde el siguiente
push, sin tocar sus repositorios.

## Durante el curso

Acepta las invitaciones de los alumnos (puedes repetirlo cuando quieras; solo
acepta repositorios que empiecen por `fia-practicas`):

```bash
python3 herramientas/entregas.py aceptar
```

## Al cerrar una práctica

```bash
# Descarga los repositorios tal y como estaban en la fecha límite
python3 herramientas/entregas.py descargar ~/Desktop/entregas_4.1 --fecha "2027-03-15 23:59"

# Notas y propuesta de defensa oral (CSV para abrir con Excel)
python3 herramientas/corregir_entregas.py 4.1 ~/Desktop/entregas_4.1 --muestra 4

# Quién ha trabajado de forma continua y quién lo ha dejado para el final
python3 herramientas/seguimiento_commits.py ~/Desktop/entregas_4.1 --entrega "2027-03-15 23:59"
```

`corregir_entregas.py` crea `notas_4.1.csv` con los puntos de cada ejercicio,
la nota sobre 10 y la columna **defensa**, que marca a quién llamar:
elegidos al azar, código idéntico al de otro alumno, o nota alta con el
notebook sin ejecutar. Con 3 o 4 defensas de 5 minutos por práctica basta para
que la nota automática sea fiable.

## Si un alumno no puede usar GitHub

Pídele el `.ipynb` por correo, ponlo en una carpeta con el nombre del alumno
como nombre de fichero (p. ej. `Garcia_Ana.ipynb`) y pasa
`corregir_entregas.py` sobre esa carpeta: funciona igual.

## Cambiar los pesos o los tests

Cada `tests/test_pX_Y.py` tiene una tabla `PUNTOS` con el peso de cada test
(suman 10). Cambia los números, haz push a `main` y listo.

Para probar un notebook suelto:

```bash
python3 herramientas/nota.py 4.1 "ruta/al/notebook.ipynb"
```
