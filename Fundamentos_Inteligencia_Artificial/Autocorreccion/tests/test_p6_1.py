"""Práctica 6.1 - IDA*.

Contrato:
    resolver_puzzle8_ida(initial_state) -> lista con el camino de estados
        (o de nodos) desde initial_state hasta la meta [0, 1, ..., 8],
        obtenido con la función ida_star del notebook y la heurística que elijas
        (admisible).
"""

from collections import deque

from fia_autograder import silencio

PATRON = "6.1"

PUNTOS = {
    "test_ida_camino_valido": 4,
    "test_ida_camino_optimo": 4,
    "test_ida_estado_meta": 2,
}

META8 = (0, 1, 2, 3, 4, 5, 6, 7, 8)

CASOS = [
    (1, 2, 0, 3, 4, 5, 6, 7, 8),   # 2 movimientos
    (3, 1, 2, 6, 4, 5, 0, 7, 8),   # 2
    (1, 4, 2, 3, 7, 5, 6, 8, 0),   # 4
    (1, 2, 5, 3, 4, 8, 6, 7, 0),   # 4
    (3, 1, 2, 4, 7, 5, 6, 0, 8),   # varios
]


def _vecinos(s):
    i = s.index(0)
    f, c = divmod(i, 3)
    out = []
    for df, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nf, nc = f + df, c + dc
        if 0 <= nf < 3 and 0 <= nc < 3:
            j = nf * 3 + nc
            n = list(s)
            n[i], n[j] = n[j], n[i]
            out.append(tuple(n))
    return out


def _optimo(inicio):
    vistos = {inicio: 0}
    cola = deque([inicio])
    while cola:
        s = cola.popleft()
        if s == META8:
            return vistos[s]
        for n in _vecinos(s):
            if n not in vistos:
                vistos[n] = vistos[s] + 1
                cola.append(n)


def _camino(nb, inicio):
    f = nb.get("resolver_puzzle8_ida")
    with silencio():
        r = f(list(inicio))
    assert r and not isinstance(r, str), f"resolver_puzzle8_ida({list(inicio)}) no devuelve un camino: {r!r}"
    camino = [tuple(getattr(x, "state", x)) for x in r]
    if camino[0] == META8 and camino[-1] == tuple(inicio):
        camino.reverse()
    return camino


def test_ida_camino_valido(nb):
    """El camino empieza en el estado inicial y cada paso es un movimiento legal."""
    for inicio in CASOS:
        camino = _camino(nb, inicio)
        assert camino[0] == inicio, f"El camino debe empezar en {inicio}"
        for a, b in zip(camino, camino[1:]):
            assert b in _vecinos(a), f"Movimiento ilegal de {a} a {b}"


def test_ida_camino_optimo(nb):
    """IDA* con heurística admisible encuentra el camino más corto."""
    for inicio in CASOS:
        camino = _camino(nb, inicio)
        assert len(camino) - 1 == _optimo(inicio), (
            f"Desde {inicio} el óptimo son {_optimo(inicio)} movimientos y tu camino tiene {len(camino) - 1}"
        )


def test_ida_estado_meta(nb):
    """El camino termina en la meta, y si ya estamos en la meta el camino es solo ese estado."""
    for inicio in CASOS:
        assert _camino(nb, inicio)[-1] == META8
    assert _camino(nb, META8) == [META8]
