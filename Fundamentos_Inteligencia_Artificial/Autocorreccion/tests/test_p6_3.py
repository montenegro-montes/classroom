"""Práctica 6.3 - Juega contra la máquina y torneo de Conecta 4.

Contrato:
    minimax3_limitado(t, turno, profundidad) -> (valor, jugada)
    bot_grupo(t, ficha) gana a bot_alfabeta_4 con X y con O (< 1 s por jugada).
    bot_iterativo(t, ficha) -> columna legal en < 1 s; gana si puede.
"""

import time

import pytest

from fia_autograder import silencio

PATRON = "6.3"

PUNTOS = {
    "test_minimax3_limitado_completo": 2,
    "test_minimax3_limitado_corto": 1,
    "test_bot_grupo_gana_con_x_y_con_o": 5,
    "test_bot_iterativo": 2,
}


def _ganador3(t):
    for a, b, c in [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]:
        if t[a] != " " and t[a] == t[b] == t[c]:
            return t[a]
    return "empate" if " " not in t else None


POSICIONES = ["         ", "X   O    ", "XX  O   O", "X O  X  O", "OX  X    "]


def _turno(t):
    return "X" if t.count("X") == t.count("O") else "O"


def test_minimax3_limitado_completo(nb):
    """Con profundidad 9 da el mismo valor que minimax3."""
    f = nb.get("minimax3_limitado")
    ref = nb.get("minimax3")
    for t in POSICIONES:
        v, j = f(t, _turno(t), 9)
        assert v == ref(t, _turno(t))[0], f"En '{t}' el valor debería ser {ref(t, _turno(t))[0]}, da {v}"
        assert j is not None and t[j] == " ", f"Jugada ilegal {j} en '{t}'"


def test_minimax3_limitado_corto(nb):
    """Con profundidad 1 devuelve una jugada legal y gana si puede en una."""
    f = nb.get("minimax3_limitado")
    _, j = f("XX OO    ", "X", 1)
    assert j == 2, "Con XX_ y profundidad 1 debe ganar en la casilla 2"
    _, j = f("         ", "X", 1)
    assert j in range(9)


@pytest.fixture(scope="module")
def partidas(nb):
    partida = nb.get("partida")
    grupo = nb.get("bot_grupo")
    ab4 = nb.get("bot_alfabeta_4")
    with silencio():
        g1, t1 = partida(grupo, ab4)
        g2, t2 = partida(ab4, grupo)
    return (g1, t1), (g2, t2)


def test_bot_grupo_gana_con_x_y_con_o(nb, partidas):
    """bot_grupo gana a alfabeta-4 con las dos fichas, a menos de 1 s por jugada."""
    (g1, t1), (g2, t2) = partidas
    assert g1 == "X", f"Con X contra alfabeta-4 el resultado es: {g1}"
    assert g2 == "O", f"Con O contra alfabeta-4 el resultado es: {g2}"
    tiempos = t1["X"] + t2["O"]
    media = sum(tiempos) / max(1, len(tiempos))
    assert media < 1, f"Tu bot tarda {media:.2f} s de media por jugada"


def test_bot_iterativo(nb):
    bot = nb.get("bot_iterativo")
    vacio, soltar, jugadas, ganador4 = nb.get("vacio"), nb.get("soltar"), nb.get("jugadas"), nb.get("ganador4")
    t = vacio()
    for c in [0, 6, 1, 6, 2]:          # X tiene tres en la fila de abajo; ahora juega O
        t = soltar(t, c, "X" if c in (0, 1, 2) else "O")
    t = soltar(t, 5, "O")              # turno de X: gana en la columna 3
    t0 = time.perf_counter()
    with silencio():
        c = bot(t, "X")
    assert time.perf_counter() - t0 < 1.5, "bot_iterativo tarda más de 1 s"
    assert c in jugadas(t), "bot_iterativo devuelve una columna ilegal"
    assert ganador4(soltar(t, c, "X")) == "X", "bot_iterativo no aprovecha la jugada ganadora"
    t0 = time.perf_counter()
    with silencio():
        c = bot(vacio(), "X")
    assert time.perf_counter() - t0 < 1.5 and c in jugadas(vacio())
