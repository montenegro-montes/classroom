# Autocorrección de las prácticas de Fundamentos de IA

Tests automáticos para poner nota a las prácticas sin corregirlas una a una.
Cada ejercicio tiene uno o varios tests con su peso, así que la nota es
**parcial por ejercicio** (sobre 10).

| Práctica | Qué se comprueba | Tests |
|---|---|---|
| 2.1 Codificaciones | Decodificación de Cantor (`cantor1_2_1`, `cantor1_2_2`) | 3 |
| 2.2 Complejidad | Ejemplo O(n!): `permutaciones` y `tsp_fuerza_bruta` | 4 |
| 3.1 CSP | Mapa de España, SEND+MORE, TWO+TWO, horario, puzzle de la cebra | 7 |
| 4.1 Búsqueda no informada | `Puzzle15Problem`, `ProblemAndalucia` con coste uniforme, grafo en profundidad | 7 |
| 5.1 Búsqueda informada | Rumanía completo, problemas 1 y 2 de las transparencias, heurística Manhattan | 8 |
| 6.1 IDA* | Puzzle 8 con IDA*: camino válido y óptimo | 3 |
| 6.2 Multiagente | `utility`, `result`, minimax y alfa-beta (gana, bloquea, empata) | 6 |

Las prácticas 2.2.1 (RSA), 3.2 y 7.1 no tienen ejercicios que completar, así
que no llevan tests: se evalúan con el mini test de clase o con la defensa.

## Cómo funciona

- Los tests **no ejecutan el notebook entero** (hay celdas lentas, que
  imprimen miles de líneas o que dibujan). Solo cargan lo que el alumno
  *define*: `import`, `def`, `class` y asignaciones de datos (`grafo = {...}`).
  Después llaman a esas funciones con casos distintos de los del notebook.
- Por eso cada ejercicio tiene un **contrato**: el nombre de la función y lo
  que debe devolver. Está escrito en el propio notebook, en un recuadro
  **🧪 Autocorrección** junto a cada ejercicio. Si un alumno cambia el nombre,
  el test se lo dice.
- Una celda con un error de sintaxis se salta, y el resto se corrige igual.
- Cada test tiene un tiempo máximo (120 s) para que un bucle infinito no
  bloquee la corrección.

Estructura:

```
Autocorreccion/
├── GUIA_PROFESOR.md         cómo montarlo y corregir (empieza por aquí)
├── GUIA_ALUMNO.md           cómo entregar (va como README en la plantilla)
├── fia_autograder/          carga segura del notebook, puntos y nota
├── tests/test_pX_Y.py       tests de cada práctica (PUNTOS = peso de cada test)
├── plantilla_alumno/        workflow de GitHub Actions y ALUMNO.txt para la plantilla
├── herramientas/
│   ├── crear_plantilla.sh       prepara el repositorio plantilla de los alumnos
│   ├── entregas.py              acepta invitaciones y descarga los repos de los alumnos
│   ├── corregir_entregas.py     notas de todos + propuesta de defensa oral
│   ├── seguimiento_commits.py   resumen de commits por alumno
│   └── nota.py                  nota de un notebook (la usa también GitHub Actions)
└── requirements.txt
```

## Cómo se usa

GitHub Classroom se retiró en agosto de 2026, así que esto funciona con GitHub
normal: una plantilla pública, un repositorio privado por alumno y GitHub
Actions para corregir en cada push. Los pasos están en
[GUIA_PROFESOR.md](GUIA_PROFESOR.md) y [GUIA_ALUMNO.md](GUIA_ALUMNO.md).

Los tests **no se copian en el repositorio del alumno**: el workflow los
descarga de este repositorio cada vez que se ejecuta. Este repositorio es
público, así que un alumno que los busque puede leerlos: es el precio de que
vean su nota al momento. Las soluciones de referencia no están aquí. En la
tabla que ve el alumno, los tests de la práctica 6.2 que darían pistas de los
fallos intencionados salen con un nombre genérico y sin mensaje de error
(`ETIQUETAS` y `SIN_MENSAJE` en `tests/test_p6_2.py`).
