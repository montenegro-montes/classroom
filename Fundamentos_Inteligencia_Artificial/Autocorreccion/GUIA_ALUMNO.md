# Prácticas de Fundamentos de IA: cómo entregar

Cada alumno tiene **un repositorio privado** para todas las prácticas de la
asignatura. Cada vez que subes un notebook, GitHub lo corrige y te enseña la
nota de cada ejercicio. Puedes subirlo tantas veces como quieras: cuenta lo que
haya en el repositorio en la fecha límite.

## 1. Crea tu repositorio (solo la primera vez)

1. Entra en GitHub con tu cuenta (si no tienes, créala; con el correo de la
   universidad puedes pedir el GitHub Student Developer Pack, pero no hace falta).
2. Abre la plantilla de la asignatura (el enlace te lo da el profesor) y pulsa
   **Use this template → Create a new repository**.
3. Nombre del repositorio: **`fia-practicas`**. Marca **Private**. Pulsa
   **Create repository**.
4. En tu repositorio: **Settings → Collaborators → Add people** y añade al
   profesor (**montenegro-montes**). Sin este paso el profesor no ve tu trabajo.
5. Abre `ALUMNO.txt`, pulsa el lápiz ✏️, escribe tus apellidos y nombre y
   pulsa **Commit changes**.

## 2. Trabaja en las prácticas

- Descarga el notebook de la práctica (o clona el repositorio) y trabaja en
  Jupyter o en VS Code como siempre.
- **No cambies el nombre del fichero ni el de las funciones** que indica el
  recuadro **🧪 Autocorrección** de cada ejercicio: los tests las buscan por
  su nombre.
- Sube tu trabajo a menudo, no solo el último día: el profesor ve cuándo has
  ido avanzando.

## 3. Sube el notebook

Sin usar git: en tu repositorio, **Add file → Upload files**, arrastra el
notebook (con el mismo nombre, sustituye al anterior) y pulsa **Commit changes**.

Con git: `git add`, `git commit` y `git push`, como siempre.

## 4. Mira tu nota

En tu repositorio, pestaña **Actions** → la ejecución más reciente →
**Summary**. Verás una tabla con ✅ o ❌ en cada ejercicio, los puntos y qué
está fallando. Tarda uno o dos minutos.

La nota automática es orientativa: el profesor puede pedirte que expliques tu
código en clase (defensa oral de unos 5 minutos). Si no sabes explicar lo que
has entregado, no cuenta.

## Problemas frecuentes

- **"No encuentro 'nombre_funcion' en el notebook"**: has cambiado el nombre
  de la función o la celda tiene un error de sintaxis.
- **No aparece ninguna ejecución en Actions**: comprueba que has subido un
  fichero `.ipynb`. También puedes lanzarla a mano en Actions →
  Autocorrección → **Run workflow**.
- **Un test tarda demasiado**: seguramente tienes un bucle infinito.
