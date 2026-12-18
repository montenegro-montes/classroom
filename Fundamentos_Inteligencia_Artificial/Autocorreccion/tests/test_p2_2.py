"""Práctica 2.2 - Complejidad.

Ejercicio: un problema O(n!).
    permutaciones(lista) -> lista con todas las ordenaciones de `lista`
    tsp_fuerza_bruta(dist) -> (coste, ruta) del viajante por fuerza bruta.
        dist es una matriz n x n; la ruta empieza en la ciudad 0, visita todas
        una vez y el coste incluye la vuelta a la ciudad 0.
"""

import itertools
import math

PATRON = "2.2 "  # con espacio para no confundirlo con 2.2.1 (RSA)

PUNTOS = {
    "test_ej_permutaciones_cantidad": 2,
    "test_ej_permutaciones_correctas": 3,
    "test_ej_tsp_coste_optimo": 3,
    "test_ej_tsp_ruta_valida": 2,
}

DIST = [
    [0, 12, 10, 19, 8],
    [12, 0, 3, 7, 2],
    [10, 3, 0, 6, 20],
    [19, 7, 6, 0, 4],
    [8, 2, 20, 4, 0],
]


def _coste(dist, ruta):
    return sum(dist[ruta[i]][ruta[(i + 1) % len(ruta)]] for i in range(len(ruta)))


def _optimo(dist):
    n = len(dist)
    return min(_coste(dist, [0, *p]) for p in itertools.permutations(range(1, n)))


def test_ej_permutaciones_cantidad(nb):
    """permutaciones devuelve n! elementos."""
    perm = nb.get("permutaciones")
    for n in range(0, 7):
        r = list(perm(list(range(n))))
        assert len(r) == math.factorial(n), f"permutaciones de {n} elementos debería dar {math.factorial(n)}, da {len(r)}"


def test_ej_permutaciones_correctas(nb):
    """Cada permutación usa todos los elementos y no hay repetidas."""
    perm = nb.get("permutaciones")
    datos = ["a", "b", "c", "d"]
    r = [tuple(p) for p in perm(list(datos))]
    assert len(r) == 24, f"Con 4 elementos debe haber 24 permutaciones, hay {len(r)}"
    assert len(set(r)) == len(r), "Hay permutaciones repetidas"
    for p in r:
        assert sorted(p) == sorted(datos), f"{p} no es una permutación de {datos}"


def test_ej_tsp_coste_optimo(nb):
    """tsp_fuerza_bruta encuentra el coste mínimo."""
    tsp = nb.get("tsp_fuerza_bruta")
    coste, _ = tsp([fila[:] for fila in DIST])
    assert coste == _optimo(DIST), f"El coste óptimo es {_optimo(DIST)}, has devuelto {coste}"
    sub = [fila[:4] for fila in DIST[:4]]
    coste, _ = tsp(sub)
    assert coste == _optimo(sub)


def test_ej_tsp_ruta_valida(nb):
    """La ruta empieza en 0, pasa una vez por cada ciudad y su coste cuadra."""
    tsp = nb.get("tsp_fuerza_bruta")
    coste, ruta = tsp([fila[:] for fila in DIST])
    ruta = list(ruta)
    if len(ruta) == len(DIST) + 1 and ruta[0] == ruta[-1]:
        ruta = ruta[:-1]  # se admite repetir la ciudad 0 al final
    assert ruta[0] == 0, "La ruta debe empezar en la ciudad 0"
    assert sorted(ruta) == list(range(len(DIST))), f"La ruta {ruta} no visita cada ciudad exactamente una vez"
    assert _coste(DIST, ruta) == coste, "El coste devuelto no coincide con el de la ruta"
