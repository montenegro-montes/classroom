"""Práctica 4.1 - Búsqueda no informada.

Contrato:
    class Puzzle15Problem(initial_state, goal_state) con is_goal(state) y
        expand(state) -> lista de estados hijos (listas de 16 números, 0 = hueco).
    class ProblemAndalucia(initial_state, goal_state) con is_goal(state) y
        expand(state) -> lista de (ciudad, coste). Ciudades: las 8 capitales,
        escritas 'Almería', 'Cádiz', 'Córdoba', 'Granada', 'Huelva', 'Jaén',
        'Málaga', 'Sevilla'.
    camino_grafo_profundidad() -> lista de estados de '1' a '8' encontrada con
        depth_first_search sobre ProblemGrafo.
"""

import heapq
import unicodedata

from fia_autograder import silencio

PATRON = "4.1"

PUNTOS = {
    "test_puzzle15_expand_esquina": 1,
    "test_puzzle15_expand_centro": 1.5,
    "test_puzzle15_bfs_resuelve": 2,
    "test_andalucia_capitales": 1,
    "test_andalucia_grafo_simetrico": 1,
    "test_andalucia_coste_uniforme_optimo": 2,
    "test_grafo_profundidad": 1.5,
}

META15 = list(range(16))


def _como_lista(s):
    return list(s)


def _vecinos15(estado):
    i = estado.index(0)
    f, c = divmod(i, 4)
    hijos = []
    for df, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nf, nc = f + df, c + dc
        if 0 <= nf < 4 and 0 <= nc < 4:
            j = nf * 4 + nc
            n = list(estado)
            n[i], n[j] = n[j], n[i]
            hijos.append(n)
    return hijos


def _hijos(problema, estado):
    with silencio():
        hijos = problema.expand(estado)
    return sorted(_como_lista(h) for h in hijos)


def test_puzzle15_expand_esquina(nb):
    """Con el hueco en una esquina hay 2 movimientos."""
    P = nb.get("Puzzle15Problem")
    p = P(list(META15), list(META15))
    assert _hijos(p, list(META15)) == sorted(_vecinos15(META15))


def test_puzzle15_expand_centro(nb):
    """Con el hueco en el centro hay 4 movimientos, y en un borde 3."""
    P = nb.get("Puzzle15Problem")
    centro = [1, 2, 3, 4, 5, 0, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    borde = [1, 2, 3, 4, 5, 6, 7, 0, 8, 9, 10, 11, 12, 13, 14, 15]
    p = P(centro, list(META15))
    assert _hijos(p, centro) == sorted(_vecinos15(centro)), "Movimientos incorrectos con el hueco en el centro"
    assert _hijos(p, borde) == sorted(_vecinos15(borde)), "Movimientos incorrectos con el hueco en el borde"


def test_puzzle15_bfs_resuelve(nb):
    """breadth_first_search resuelve un puzzle 15 a 3 movimientos."""
    P = nb.get("Puzzle15Problem")
    bfs = nb.get("breadth_first_search")
    # a 3 movimientos de la meta (hueco: abajo, derecha, arriba)
    inicio = [4, 0, 2, 3, 5, 1, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    p = P(list(inicio), list(META15))
    with silencio():
        nodo = bfs(p)
    assert nodo != "failure" and nodo is not None, "No se encuentra solución"
    camino = []
    while nodo is not None:
        camino.append(_como_lista(nodo.state))
        nodo = nodo.parent
    camino.reverse()
    assert camino[0] == inicio and camino[-1] == META15
    for a, b in zip(camino, camino[1:]):
        assert b in _vecinos15(a), f"Movimiento ilegal de {a} a {b}"
    assert len(camino) - 1 == 3, f"BFS debería encontrar la solución de 3 movimientos, encuentra {len(camino) - 1}"


# ------------------------------------------------------------------ Andalucía
CAPITALES = ["Almería", "Cádiz", "Córdoba", "Granada", "Huelva", "Jaén", "Málaga", "Sevilla"]


def _nfc(s):
    return unicodedata.normalize("NFC", s) if isinstance(s, str) else s


def _grafo_alumno(P):
    """Reconstruye el grafo a partir de expand()."""
    p = P(CAPITALES[0], CAPITALES[1])
    grafo = {}
    for c in CAPITALES:
        with silencio():
            grafo[c] = {_nfc(h): coste for h, coste in p.expand(c)}
    return grafo


def test_andalucia_capitales(nb):
    """Todas las capitales tienen vecinos y los costes son positivos."""
    grafo = _grafo_alumno(nb.get("ProblemAndalucia"))
    sin = [c for c in CAPITALES if not grafo[c]]
    assert not sin, f"Capitales sin carreteras (o mal escritas): {sin}"
    for c, vec in grafo.items():
        for v, coste in vec.items():
            assert coste > 0, f"Coste no positivo entre {c} y {v}"


def test_andalucia_grafo_simetrico(nb):
    """Si hay carretera de A a B también la hay de B a A con el mismo coste."""
    grafo = _grafo_alumno(nb.get("ProblemAndalucia"))
    for c, vec in grafo.items():
        for v, coste in vec.items():
            if v in grafo:
                assert grafo[v].get(c) == coste, f"{c}->{v} cuesta {coste} pero {v}->{c} cuesta {grafo[v].get(c)}"


def _dijkstra(grafo, origen, destino):
    dist = {origen: 0}
    cola = [(0, origen)]
    while cola:
        d, u = heapq.heappop(cola)
        if u == destino:
            return d
        if d > dist.get(u, float("inf")):
            continue
        for v, c in grafo.get(u, {}).items():
            if d + c < dist.get(v, float("inf")):
                dist[v] = d + c
                heapq.heappush(cola, (d + c, v))
    return None


def test_andalucia_coste_uniforme_optimo(nb):
    """uniform_cost_search devuelve el camino de coste mínimo entre capitales."""
    P = nb.get("ProblemAndalucia")
    ucs = nb.get("uniform_cost_search")
    grafo = _grafo_alumno(P)
    pares = [("Huelva", "Almería"), ("Cádiz", "Jaén"), ("Málaga", "Córdoba")]
    for a, b in pares:
        with silencio():
            nodo = ucs(P(a, b))
        esperado = _dijkstra(grafo, a, b)
        assert nodo != "failure" and esperado is not None, f"No hay camino de {a} a {b}"
        assert nodo.cost == esperado, f"De {a} a {b} el coste mínimo es {esperado}, sale {nodo.cost}"


# ---------------------------------------------------------- grafo profundidad
SUCESORES = {
    "1": ["2", "3"], "2": ["4", "6"], "3": ["4", "5", "7"], "4": ["5"],
    "5": ["6", "7"], "6": ["7", "8"], "7": ["8"],
}


def test_grafo_profundidad(nb):
    """camino_grafo_profundidad() devuelve un camino válido de '1' a '8'."""
    f = nb.get("camino_grafo_profundidad")
    with silencio():
        camino = f()
    assert camino, "camino_grafo_profundidad() no devuelve el camino"
    camino = [str(getattr(x, "state", x)) for x in camino]
    if camino[0] == "8":
        camino.reverse()  # se admite devolverlo del objetivo al inicio
    assert camino[0] == "1" and camino[-1] == "8", f"El camino debe ir de '1' a '8': {camino}"
    for a, b in zip(camino, camino[1:]):
        assert b in SUCESORES.get(a, []), f"No hay arco de {a} a {b}"
