"""Práctica 4.2 - Búsqueda animada en el mapa de Andalucía.

Contrato:
    par_voraz_no_optimo() -> (origen, destino) en el que voraz no es óptima.
    COORD / CARRETERAS con al menos una ciudad nueva con dos carreteras.
    buscar_ponderada(inicio, objetivo, peso) -> (camino, coste, nodos_expandidos).
"""

from fia_autograder import silencio

PATRON = "4.2"

PUNTOS = {
    "test_par_voraz_no_optimo": 3,
    "test_ciudad_nueva": 1.5,
    "test_admisible_con_ciudad_nueva": 1.5,
    "test_ponderada_peso_1_es_astar": 2,
    "test_ponderada_peso_2_camino_valido": 2,
}

ORIGINALES = {"Almería", "Cádiz", "Córdoba", "Granada", "Huelva", "Jaén", "Málaga", "Sevilla", "Antequera",
              "Ronda", "Marbella", "Jerez", "Écija", "Motril", "Úbeda", "Algeciras", "Lucena", "Guadix"}


def _buscar(nb, a, b, e):
    with silencio():
        return nb.get("buscar")(a, b, e)


def test_par_voraz_no_optimo(nb):
    with silencio():
        par = nb.get("par_voraz_no_optimo")()
    assert par and all(par), "par_voraz_no_optimo() no devuelve un par"
    a, b = par
    _, c_voraz, _ = _buscar(nb, a, b, "voraz")
    _, c_astar, _ = _buscar(nb, a, b, "A*")
    assert c_voraz > c_astar, f"De {a} a {b} voraz cuesta {c_voraz} y A* {c_astar}: voraz sí es óptima ahí"


def _nuevas(nb):
    return set(nb.get("COORD")) - ORIGINALES


def test_ciudad_nueva(nb):
    nuevas = _nuevas(nb)
    assert nuevas, "No has añadido ninguna ciudad a COORD"
    carreteras = nb.get("CARRETERAS")
    for c in nuevas:
        n = sum(1 for a, b, _ in carreteras if c in (a, b))
        assert n >= 2, f"{c} tiene {n} carreteras; pon al menos dos"


def test_admisible_con_ciudad_nueva(nb):
    assert _nuevas(nb), "No has añadido ninguna ciudad a COORD"
    lr = nb.get("linea_recta")
    malas = [(a, b, d) for a, b, d in nb.get("CARRETERAS") if d < lr(a, b)]
    assert not malas, f"Carreteras más cortas que la línea recta (la heurística deja de ser admisible): {malas}"


def _camino_valido(nb, camino, coste, a, b):
    grafo = nb.get("GRAFO")
    assert camino and camino[0] == a and camino[-1] == b, f"El camino debe ir de {a} a {b}"
    total = 0
    for x, y in zip(camino, camino[1:]):
        d = dict(grafo[x]).get(y)
        assert d is not None, f"No hay carretera de {x} a {y}"
        total += d
    assert total == coste, f"El coste devuelto ({coste}) no coincide con el del camino ({total})"


def test_ponderada_peso_1_es_astar(nb):
    f = nb.get("buscar_ponderada")
    for a, b in [("Huelva", "Almería"), ("Cádiz", "Úbeda"), ("Málaga", "Jaén")]:
        with silencio():
            camino, coste, exp = f(a, b, 1)
        _, c_astar, _ = _buscar(nb, a, b, "A*")
        _camino_valido(nb, camino, coste, a, b)
        assert coste == c_astar, f"Con peso 1 debe dar el óptimo ({c_astar} km) de {a} a {b}, da {coste}"
        assert isinstance(exp, int) and exp > 0, "Debe devolver el número de nodos expandidos"


def test_ponderada_peso_2_camino_valido(nb):
    f = nb.get("buscar_ponderada")
    for a, b in [("Huelva", "Almería"), ("Cádiz", "Úbeda")]:
        with silencio():
            camino, coste, exp = f(a, b, 2)
        _, c_astar, _ = _buscar(nb, a, b, "A*")
        _camino_valido(nb, camino, coste, a, b)
        assert coste >= c_astar
