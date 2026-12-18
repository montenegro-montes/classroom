"""Práctica 2.2 (mejorada) - Complejidad: medir, comparar y descubrir.

Sección 3: MIS_RESPUESTAS (detective de complejidad).
Sección 5: todas_las_ordenaciones(lista, c).
"""

import itertools
import math

PATRON = "2.2 (mejorada)"

PUNTOS = {
    "test_misterio_1": 1,
    "test_misterio_2": 1,
    "test_misterio_3": 1,
    "test_misterio_4": 1,
    "test_misterio_5": 1,
    "test_ordenaciones_todas": 3,
    "test_ordenaciones_cuenta_pasos": 1,
    "test_ordenaciones_sin_itertools": 1,
}

SIN_MENSAJE = ["test_misterio_1", "test_misterio_2", "test_misterio_3", "test_misterio_4", "test_misterio_5"]

_SOL = bytes.fromhex("4f286c6f67206e297c4f286ec2b2297c4f286e206c6f67206e297c4f2831297c4f286e29").decode().split("|")


def _norm(s):
    return str(s).replace(" ", "").replace("^2", "²").replace("**2", "²").lower()


def _misterio(nb, i):
    r = nb.get("MIS_RESPUESTAS")
    clave = f"misterio {i}"
    assert clave in r, f"falta '{clave}' en MIS_RESPUESTAS"
    acierto = _norm(r[clave]) == _norm(_SOL[i - 1])
    assert acierto, f"{clave}: respuesta incorrecta"


def test_misterio_1(nb):
    _misterio(nb, 1)


def test_misterio_2(nb):
    _misterio(nb, 2)


def test_misterio_3(nb):
    _misterio(nb, 3)


def test_misterio_4(nb):
    _misterio(nb, 4)


def test_misterio_5(nb):
    _misterio(nb, 5)


class _Contador:
    def __init__(self):
        self.pasos = 0

    def paso(self, k=1):
        self.pasos += k


def test_ordenaciones_todas(nb):
    """Devuelve todas las permutaciones, sin repetir."""
    f = nb.get("todas_las_ordenaciones")
    for lista in ([], [7], [1, 2], [3, 1, 2], ["a", "b", "c", "d"], list(range(6))):
        r = f(list(lista), _Contador())
        r = [tuple(x) for x in r]
        esperado = set(itertools.permutations(lista))
        assert len(r) == len(esperado) or (not lista and len(r) <= 1), \
            f"con {lista} deberían salir {len(esperado)} permutaciones y salen {len(r)}"
        if lista:
            assert set(r) == esperado, f"con {lista} faltan permutaciones o hay alguna mal"


def test_ordenaciones_cuenta_pasos(nb):
    """Un paso por permutación."""
    f = nb.get("todas_las_ordenaciones")
    for n in range(2, 8):
        c = _Contador()
        f(list(range(n)), c)
        assert c.pasos == math.factorial(n), f"con n = {n} cuenta {c.pasos} pasos y deberían ser {n}! = {math.factorial(n)}"


def _nombres(code):
    out = set(code.co_names)
    for k in code.co_consts:
        if hasattr(k, "co_names"):
            out |= _nombres(k)
    return out


def test_ordenaciones_sin_itertools(nb):
    """No usa itertools."""
    f = nb.get("todas_las_ordenaciones")
    assert f(list(range(3)), _Contador()), "todas_las_ordenaciones aún no devuelve nada"
    usados = _nombres(f.__code__)
    prohibidos = {"itertools", "permutations"}
    globales = {n for n in usados if n in f.__globals__}
    for n in globales:
        obj = f.__globals__[n]
        if getattr(obj, "__module__", "") == "itertools" or getattr(obj, "__name__", "") == "itertools":
            prohibidos.add(n)
    assert not (usados & prohibidos), "no se puede usar itertools"
