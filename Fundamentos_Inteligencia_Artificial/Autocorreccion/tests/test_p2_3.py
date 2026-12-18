"""Práctica 2.3 - ¿Cuánto tardaría tu ordenador?

Contrato:
    fib_memo(n) -> n-ésimo número de Fibonacci, rápido también para n = 10_000.
    tamano_maximo(segundos, seg_por_paso, complejidad) -> mayor n con
        pasos(n) * seg_por_paso <= segundos; pasos = n**2, 2**n o n!
        según complejidad sea "n^2", "2^n" o "n!".
"""

import math
import time

PATRON = "2.3"

PUNTOS = {
    "test_fib_memo_valores": 3,
    "test_fib_memo_rapido": 2,
    "test_tamano_maximo_cuadratico": 1.5,
    "test_tamano_maximo_exponencial": 1.5,
    "test_tamano_maximo_factorial": 2,
}


def _fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def _maximo(segundos, s, pasos):
    n = 1
    while pasos(n + 1) * s <= segundos:
        n += 1
    return n


def test_fib_memo_valores(nb):
    f = nb.get("fib_memo")
    for n in [0, 1, 2, 3, 10, 20, 35, 100]:
        assert f(n) == _fib(n), f"fib_memo({n}) debe ser {_fib(n)}, da {f(n)}"


def test_fib_memo_rapido(nb):
    """fib_memo(10_000) en menos de 1 s (y sin quedarse sin pila)."""
    f = nb.get("fib_memo")
    t0 = time.perf_counter()
    r = f(10_000)
    t = time.perf_counter() - t0
    assert r == _fib(10_000), "fib_memo(10_000) no da el valor correcto"
    assert t < 1, f"fib_memo(10_000) tarda {t:.2f} s"


def _comprueba(nb, complejidad, pasos):
    f = nb.get("tamano_maximo")
    for segundos, s in [(3600, 1e-7), (3600, 1e-10), (60, 1e-6), (1, 1e-3)]:
        esperado = _maximo(segundos, s, pasos)
        r = f(segundos, s, complejidad)
        assert r == esperado, f"tamano_maximo({segundos}, {s}, '{complejidad}') debe ser {esperado}, da {r}"


def test_tamano_maximo_cuadratico(nb):
    _comprueba(nb, "n^2", lambda n: n ** 2)


def test_tamano_maximo_exponencial(nb):
    _comprueba(nb, "2^n", lambda n: 2 ** n)


def test_tamano_maximo_factorial(nb):
    _comprueba(nb, "n!", math.factorial)
