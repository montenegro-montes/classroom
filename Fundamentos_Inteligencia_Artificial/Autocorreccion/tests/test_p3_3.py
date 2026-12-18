"""Práctica 3.3 - Sudoku visual, concurso y horario de exámenes.

Contrato:
    minimo_dias(asignaturas, fijas, prohibidos, comunes) -> int
    horario_lo_mas_tarde(asignaturas, fijas, prohibidos, comunes, dias, asignatura)
        -> dict {asignatura: día} válido con `asignatura` lo más tarde posible.
"""

import itertools

from fia_autograder import silencio

PATRON = "3.3"

PUNTOS = {
    "test_minimo_dias_pequeno": 2.5,
    "test_minimo_dias_con_fijas": 2.5,
    "test_lo_mas_tarde_valido": 2,
    "test_lo_mas_tarde_optimo": 3,
}

ASIG = {"A": 1, "B": 1, "C": 1, "D": 2, "E": 2, "F": 3}
COMUNES = [("A", "D"), ("C", "F")]


def _valido(h, asig, fijas, prohibidos, comunes, dias):
    if set(h) != set(asig):
        return False
    for a, d in h.items():
        if d not in dias or d in prohibidos.get(a, []) or (a in fijas and fijas[a] != d):
            return False
    for a, b in itertools.combinations(asig, 2):
        if asig[a] == asig[b] and abs(h[a] - h[b]) < 2:
            return False
    return all(h[a] != h[b] for a, b in comunes)


def _soluciones(asig, fijas, prohibidos, comunes, dias):
    nombres = list(asig)
    doms = [[fijas[a]] if a in fijas else [d for d in dias if d not in prohibidos.get(a, [])] for a in nombres]
    for combo in itertools.product(*doms):
        h = dict(zip(nombres, combo))
        if _valido(h, asig, fijas, prohibidos, comunes, dias):
            yield h


def _minimo(asig, fijas, prohibidos, comunes):
    for n in range(1, 30):
        if next(_soluciones(asig, fijas, prohibidos, comunes, range(1, n + 1)), None):
            return n


def _llamar(nb, nombre, *args):
    f = nb.get(nombre)
    with silencio():
        return f(*args)


def test_minimo_dias_pequeno(nb):
    esperado = _minimo(ASIG, {}, {}, COMUNES)
    r = _llamar(nb, "minimo_dias", dict(ASIG), {}, {}, list(COMUNES))
    assert r == esperado, f"Con este ejemplo el mínimo son {esperado} días, sale {r}"


def test_minimo_dias_con_fijas(nb):
    fijas, prohibidos = {"E": 6}, {"A": [1, 2]}
    esperado = _minimo(ASIG, fijas, prohibidos, COMUNES)
    r = _llamar(nb, "minimo_dias", dict(ASIG), dict(fijas), dict(prohibidos), list(COMUNES))
    assert r == esperado, f"Con fechas fijas y prohibidas el mínimo son {esperado} días, sale {r}"


def test_lo_mas_tarde_valido(nb):
    dias = list(range(1, 9))
    h = _llamar(nb, "horario_lo_mas_tarde", dict(ASIG), {}, {"F": [8]}, list(COMUNES), dias, "D")
    assert h, "horario_lo_mas_tarde no devuelve horario"
    assert _valido(h, ASIG, {}, {"F": [8]}, COMUNES, dias), f"El horario devuelto no cumple las restricciones: {h}"


def test_lo_mas_tarde_optimo(nb):
    dias = list(range(1, 9))
    for asignatura, prohibidos in [("D", {"F": [8]}), ("A", {"A": [8]}), ("F", {})]:
        mejor = max(h[asignatura] for h in _soluciones(ASIG, {}, prohibidos, COMUNES, dias))
        h = _llamar(nb, "horario_lo_mas_tarde", dict(ASIG), {}, dict(prohibidos), list(COMUNES), dias, asignatura)
        assert h and _valido(h, ASIG, {}, prohibidos, COMUNES, dias), "El horario devuelto no es válido"
        assert h[asignatura] == mejor, f"{asignatura} puede ir el día {mejor}, y la pones el día {h[asignatura]}"
