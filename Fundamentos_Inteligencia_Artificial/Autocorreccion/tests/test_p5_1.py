"""Práctica 5.1 - Búsqueda informada.

Contrato:
    grafo_rumania: dict {ciudad: {vecina: km}} con el mapa COMPLETO de Rumanía
        (20 ciudades, carreteras en los dos sentidos).
    grafo_ejercicio1, heuristica_ejercicio1: problema 1 de las transparencias
        (ciudades 'A'..'G', heurística como dict {ciudad: h}).
    grafo_ejercicio2, heuristica_ejercicio2: problema 2 (ciudades 'A'..'K',
        carreteras en los dos sentidos, heurística = distancia aérea a F).
    heuristic_Manhattan(state) -> suma de distancias Manhattan de cada pieza
        (sin contar el hueco) a su posición en la meta [0, 1, ..., 8].
Los tests usan la función best_first_search del propio notebook.
"""

import heapq
from collections import deque

from fia_autograder import silencio

PATRON = "5.1"

PUNTOS = {
    "test_rumania_completo": 1.5,
    "test_rumania_astar": 1,
    "test_ejercicio1_datos": 1,
    "test_ejercicio1_greedy_y_astar": 1.5,
    "test_ejercicio2_datos": 1,
    "test_ejercicio2_astar": 1.5,
    "test_manhattan_valores": 1.5,
    "test_manhattan_astar_optimo": 1,
}

H_BUCAREST = {
    "Arad": 366, "Bucharest": 0, "Craiova": 160, "Drobeta": 242, "Eforie": 161,
    "Fagaras": 176, "Giurgiu": 77, "Hirsova": 151, "Iasi": 226, "Lugoj": 244,
    "Mehadia": 241, "Neamt": 234, "Oradea": 380, "Pitesti": 100, "Rimnicu Vilcea": 193,
    "Sibiu": 253, "Timisoara": 329, "Urziceni": 80, "Vaslui": 199, "Zerind": 374,
}

CARRETERAS_RUMANIA = [
    ("Arad", "Zerind", 75), ("Arad", "Sibiu", 140), ("Arad", "Timisoara", 118),
    ("Zerind", "Oradea", 71), ("Oradea", "Sibiu", 151), ("Timisoara", "Lugoj", 111),
    ("Lugoj", "Mehadia", 70), ("Mehadia", "Drobeta", 75), ("Drobeta", "Craiova", 120),
    ("Craiova", "Rimnicu Vilcea", 146), ("Craiova", "Pitesti", 138),
    ("Sibiu", "Rimnicu Vilcea", 80), ("Rimnicu Vilcea", "Pitesti", 97),
    ("Sibiu", "Fagaras", 99), ("Fagaras", "Bucharest", 211), ("Pitesti", "Bucharest", 101),
    ("Bucharest", "Giurgiu", 90), ("Bucharest", "Urziceni", 85), ("Urziceni", "Hirsova", 98),
    ("Hirsova", "Eforie", 86), ("Urziceni", "Vaslui", 142), ("Vaslui", "Iasi", 92),
    ("Iasi", "Neamt", 87),
]

EJ1 = [("A", "B", 10), ("A", "C", 15), ("B", "D", 5), ("B", "E", 15), ("C", "E", 5),
       ("C", "F", 15), ("D", "G", 20), ("E", "F", 5), ("E", "G", 5), ("F", "G", 20)]
H_EJ1 = {"A": 19, "B": 9, "C": 9, "D": 4, "E": 4, "F": 3, "G": 0}

EJ2 = [("A", "C", 63), ("A", "D", 75), ("A", "F", 44), ("B", "C", 61), ("B", "D", 77),
       ("B", "G", 64), ("C", "D", 29), ("D", "E", 38), ("D", "H", 56), ("D", "K", 34),
       ("E", "F", 58), ("E", "K", 59), ("G", "H", 27), ("G", "J", 55), ("H", "I", 35),
       ("H", "K", 44), ("I", "J", 40)]
H_EJ2 = {"A": 38, "B": 97, "C": 59, "D": 62, "E": 46, "F": 0, "G": 111, "H": 112,
         "I": 139, "J": 158, "K": 87}


class _Problema:
    def __init__(self, grafo, inicio, meta, h):
        self.graph = grafo
        self.initial_state = inicio
        self.goal_state = meta
        self.heuristic = h

    def is_goal(self, s):
        return s == self.goal_state

    def expand(self, s):
        return list(self.graph.get(s, {}).items())


def _buscar(nb, grafo, inicio, meta, h, tipo):
    bfs = nb.get("best_first_search")
    p = _Problema(grafo, inicio, meta, h)
    if tipo == "greedy":
        f = lambda n: h(n.state)  # noqa: E731
    else:
        f = lambda n: n.cost + h(n.state)  # noqa: E731
    with silencio():
        nodo = bfs(p, f)
    assert nodo != "failure" and nodo is not None, f"No se encuentra camino de {inicio} a {meta}"
    camino = []
    coste = nodo.cost
    while nodo is not None:
        camino.append(nodo.state)
        nodo = nodo.parent
    return list(reversed(camino)), coste


def _dijkstra(grafo, o, d):
    dist = {o: 0}
    cola = [(0, o)]
    while cola:
        c, u = heapq.heappop(cola)
        if u == d:
            return c
        for v, w in grafo.get(u, {}).items():
            if c + w < dist.get(v, float("inf")):
                dist[v] = c + w
                heapq.heappush(cola, (c + w, v))
    return None


def _h(tabla):
    if callable(tabla):
        return tabla
    return lambda c: tabla[c]


# -------------------------------------------------------------------- Rumanía
def test_rumania_completo(nb):
    """grafo_rumania tiene las 23 carreteras en los dos sentidos."""
    g = nb.get("grafo_rumania")
    faltan = set(H_BUCAREST) - set(g)
    assert not faltan, f"Faltan ciudades en grafo_rumania: {sorted(faltan)}"
    for a, b, km in CARRETERAS_RUMANIA:
        assert g[a].get(b) == km, f"Falta (o está mal) la carretera {a} -> {b} ({km} km)"
        assert g[b].get(a) == km, f"Falta (o está mal) la carretera {b} -> {a} ({km} km)"


def test_rumania_astar(nb):
    """A* encuentra los caminos óptimos a Bucarest, también desde el este."""
    g = nb.get("grafo_rumania")
    h = lambda c: H_BUCAREST[c]  # noqa: E731
    camino, coste = _buscar(nb, g, "Arad", "Bucharest", h, "astar")
    assert coste == 418, f"Arad -> Bucharest con A* debe costar 418, sale {coste}"
    camino, coste = _buscar(nb, g, "Neamt", "Bucharest", h, "astar")
    assert coste == 406, f"Neamt -> Bucharest con A* debe costar 406, sale {coste}"


# --------------------------------------------------------------- Ejercicio 1
def test_ejercicio1_datos(nb):
    """Grafo y heurística del problema 1 como en las transparencias."""
    g = nb.get("grafo_ejercicio1")
    h = nb.get("heuristica_ejercicio1")
    for a, b, km in EJ1:
        assert g.get(a, {}).get(b) == km or g.get(b, {}).get(a) == km, f"Falta la carretera {a}-{b} ({km} km)"
    hf = _h(h)
    for c, v in H_EJ1.items():
        assert hf(c) == v, f"h({c}) debe ser {v}"


def test_ejercicio1_greedy_y_astar(nb):
    """Greedy: A-B-D-G (35). A*: A-C-E-G (25)."""
    g = nb.get("grafo_ejercicio1")
    h = _h(nb.get("heuristica_ejercicio1"))
    camino, coste = _buscar(nb, g, "A", "G", h, "greedy")
    assert (camino, coste) == (["A", "B", "D", "G"], 35), f"Greedy: se esperaba A-B-D-G (35), sale {camino} ({coste})"
    camino, coste = _buscar(nb, g, "A", "G", h, "astar")
    assert (camino, coste) == (["A", "C", "E", "G"], 25), f"A*: se esperaba A-C-E-G (25), sale {camino} ({coste})"


# --------------------------------------------------------------- Ejercicio 2
def test_ejercicio2_datos(nb):
    """Grafo (en los dos sentidos) y heurística del problema 2."""
    g = nb.get("grafo_ejercicio2")
    h = _h(nb.get("heuristica_ejercicio2"))
    for a, b, km in EJ2:
        assert g.get(a, {}).get(b) == km, f"Falta la carretera {a} -> {b} ({km} km)"
        assert g.get(b, {}).get(a) == km, f"Falta la carretera {b} -> {a} ({km} km)"
    for c, v in H_EJ2.items():
        assert h(c) == v, f"h({c}) debe ser {v}"


def test_ejercicio2_astar(nb):
    """A* de J a F encuentra el camino de coste mínimo."""
    g = nb.get("grafo_ejercicio2")
    h = _h(nb.get("heuristica_ejercicio2"))
    camino, coste = _buscar(nb, g, "J", "F", h, "astar")
    optimo = _dijkstra(g, "J", "F")
    assert camino[0] == "J" and camino[-1] == "F"
    assert coste == optimo, f"A* de J a F debe costar {optimo}, sale {coste}"


# -------------------------------------------------------------- Manhattan
META8 = (0, 1, 2, 3, 4, 5, 6, 7, 8)


def _manhattan(s):
    total = 0
    for i, v in enumerate(s):
        if v:
            total += abs(i // 3 - v // 3) + abs(i % 3 - v % 3)
    return total


ESTADOS = [
    META8,
    (1, 2, 0, 3, 4, 5, 6, 7, 8),
    (8, 7, 6, 5, 4, 3, 2, 1, 0),
    (7, 2, 4, 5, 0, 6, 8, 3, 1),
    (3, 1, 2, 6, 4, 5, 0, 7, 8),
    (1, 0, 2, 3, 4, 5, 6, 7, 8),
]


def test_manhattan_valores(nb):
    """heuristic_Manhattan calcula bien la distancia (con lista o tupla)."""
    h = nb.get("heuristic_Manhattan")
    for s in ESTADOS:
        assert h(tuple(s)) == _manhattan(s), f"heuristic_Manhattan({s}) debe ser {_manhattan(s)}, da {h(tuple(s))}"
        assert h(list(s)) == _manhattan(s), "heuristic_Manhattan debe funcionar también con listas"


def _bfs_coste(inicio):
    vistos = {inicio: 0}
    cola = deque([inicio])
    while cola:
        s = cola.popleft()
        if s == META8:
            return vistos[s]
        i = s.index(0)
        f, c = divmod(i, 3)
        for df, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nf, nc = f + df, c + dc
            if 0 <= nf < 3 and 0 <= nc < 3:
                j = nf * 3 + nc
                n = list(s)
                n[i], n[j] = n[j], n[i]
                n = tuple(n)
                if n not in vistos:
                    vistos[n] = vistos[s] + 1
                    cola.append(n)


def test_manhattan_astar_optimo(nb):
    """A* con Manhattan resuelve el puzzle 8 con el número mínimo de movimientos."""
    h = nb.get("heuristic_Manhattan")
    P = nb.get("Puzzle8Problem")
    bfs = nb.get("best_first_search")
    for inicio in [(3, 1, 2, 6, 4, 5, 0, 7, 8), (1, 4, 2, 3, 7, 5, 6, 8, 0), (3, 1, 2, 4, 0, 5, 6, 7, 8)]:
        p = P(list(inicio), list(META8))
        with silencio():
            nodo = bfs(p, lambda n: n.cost + h(n.state))
        assert nodo != "failure"
        assert nodo.cost == _bfs_coste(inicio), f"Desde {inicio} el óptimo son {_bfs_coste(inicio)} movimientos"
