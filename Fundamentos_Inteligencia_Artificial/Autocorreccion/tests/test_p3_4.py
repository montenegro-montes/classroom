"""Práctica 3.4 - Carrera de heurísticas CSP.

Contrato:
    reinas_rapidas(n) -> dict {columna: fila} con una solución de las n-reinas.
    horario_csp() -> CSP (la clase del notebook) con el horario de la Práctica 3.1.
"""

import time

from fia_autograder import silencio

PATRON = "3.4"

PUNTOS = {
    "test_reinas_30": 3,
    "test_reinas_60": 2,
    "test_horario_csp_estructura": 1.5,
    "test_horario_csp_resuelve": 3.5,
}

ASIGNATURAS = ["Lengua", "Inglés", "Matemáticas", "Física", "Filosofía", "Biología"]


def _reinas_ok(sol, n):
    filas = [sol[c] for c in range(n)]
    assert sorted(filas) == list(range(n)), "Debe haber una reina en cada fila y en cada columna"
    for i in range(n):
        for j in range(i + 1, n):
            assert abs(filas[i] - filas[j]) != j - i, f"Las reinas de las columnas {i} y {j} se atacan en diagonal"


def _reinas(nb, n, limite):
    f = nb.get("reinas_rapidas")
    t0 = time.perf_counter()
    with silencio():
        sol = f(n)
    t = time.perf_counter() - t0
    assert sol, f"reinas_rapidas({n}) no devuelve solución"
    sol = dict(sol) if not isinstance(sol, (list, tuple)) else dict(enumerate(sol))
    _reinas_ok(sol, n)
    assert t < limite, f"reinas_rapidas({n}) tarda {t:.1f} s (máximo {limite} s)"


def test_reinas_30(nb):
    _reinas(nb, 30, 20)


def test_reinas_60(nb):
    _reinas(nb, 60, 40)


def test_horario_csp_estructura(nb):
    with silencio():
        csp = nb.get("horario_csp")()
    assert csp is not None, "horario_csp() no devuelve nada"
    assert isinstance(csp, nb.get("CSP")), "horario_csp() debe devolver un objeto CSP"
    assert sorted(csp.variables) == sorted(ASIGNATURAS), "Las variables deben ser las 6 asignaturas"
    for a in ASIGNATURAS:
        assert set(csp.dominios[a]) <= set(range(1, 7)), f"El dominio de {a} debe estar en las horas 1..6"


def _valido(h):
    assert sorted(h[a] for a in ASIGNATURAS) == [1, 2, 3, 4, 5, 6], "Cada hora debe tener una asignatura"
    assert abs(h["Lengua"] - h["Inglés"]) != 1, "Lengua e Inglés no pueden ser adyacentes"
    assert h["Matemáticas"] not in (1, 6), "Matemáticas no puede ir a primera ni a última hora"
    assert h["Física"] > h["Matemáticas"], "Física debe ir después de Matemáticas"
    assert h["Filosofía"] in (2, 4), "Filosofía solo puede ir a 2ª o 4ª hora"


def test_horario_csp_resuelve(nb):
    """Con distintas configuraciones de resolver, la solución cumple el enunciado."""
    resolver = nb.get("resolver")
    with silencio():
        csp = nb.get("horario_csp")()
        for conf in [("estatico", "estatico", "ninguna"), ("mrv", "estatico", "fc"), ("mrv+grado", "lcv", "mac")]:
            sol, _ = resolver(csp, *conf)
            assert sol, f"resolver no encuentra horario con {conf}"
            _valido(sol)
