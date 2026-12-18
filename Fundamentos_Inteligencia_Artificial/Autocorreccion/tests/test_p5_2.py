"""Práctica 5.2 - Concurso de heurísticas Puzzle 8.

Contrato: mi_heuristica(s) admisible, consistente y mejor que Manhattan.
Se usan a_estrella, banco, sucesores, OBJETIVO y h_manhattan del notebook.
"""

import random

import pytest

PATRON = "5.2"

PUNTOS = {
    "test_admisible": 4,
    "test_consistente": 2,
    "test_mejor_que_manhattan": 4,
}

N_PUZZLES = 20


@pytest.fixture(scope="module")
def datos(nb):
    banco = nb.get("banco")(N_PUZZLES, 2027)  # semilla distinta de la del notebook
    a_estrella = nb.get("a_estrella")
    man = nb.get("h_manhattan")
    optimos = [a_estrella(p, man) for p in banco]
    return banco, optimos


def _distinta_de_manhattan(nb, banco):
    h, man = nb.get("mi_heuristica"), nb.get("h_manhattan")
    assert any(h(p) != man(p) for p in banco), "mi_heuristica todavía es igual que Manhattan"


def test_admisible(nb, datos):
    """h nunca supera el coste óptimo y A* con h encuentra siempre el óptimo."""
    _distinta_de_manhattan(nb, datos[0])
    h = nb.get("mi_heuristica")
    a_estrella = nb.get("a_estrella")
    banco, optimos = datos
    for p, (opt, _) in zip(banco, optimos):
        assert h(p) <= opt, f"h({p}) = {h(p)} es mayor que el coste óptimo {opt}: no es admisible"
        coste, _ = a_estrella(p, h)
        assert coste == opt, f"Con tu heurística A* da {coste} movimientos en {p}, y el óptimo es {opt}"
    assert h(nb.get("OBJETIVO")) == 0, "h(OBJETIVO) debe ser 0"


def test_consistente(nb, datos):
    """|h(s) - h(t)| <= 1 entre estados vecinos."""
    _distinta_de_manhattan(nb, datos[0])
    h = nb.get("mi_heuristica")
    sucesores = nb.get("sucesores")
    banco, _ = datos
    rnd = random.Random(5)
    for p in banco:
        s = p
        for _ in range(15):
            vecinos = list(sucesores(s))
            for t in vecinos:
                assert h(s) <= 1 + h(t), f"h({s}) = {h(s)} > 1 + h({t}) = {1 + h(t)}: no es consistente"
            s = rnd.choice(vecinos)


def test_mejor_que_manhattan(nb, datos):
    """En total, A* con tu heurística expande menos nodos que con Manhattan."""
    h = nb.get("mi_heuristica")
    a_estrella = nb.get("a_estrella")
    banco, optimos = datos
    total_man = sum(e for _, e in optimos)
    total = sum(a_estrella(p, h)[1] for p in banco)
    assert total < total_man, f"Tu heurística expande {total} nodos y Manhattan {total_man}"
