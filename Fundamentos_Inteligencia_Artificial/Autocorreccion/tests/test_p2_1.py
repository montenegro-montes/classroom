"""Práctica 2.1 - Codificaciones.

Ejercicio 1: decodificación de Cantor.
    cantor1_2_1(z) -> primera componente x
    cantor1_2_2(z) -> segunda componente y
tal que cantor2_1(cantor1_2_1(z), cantor1_2_2(z)) == z.
"""

PATRON = "2.1 "  # con espacio para no confundirlo con 2.2.1

PUNTOS = {
    "test_ej1_primera_componente": 3,
    "test_ej1_segunda_componente": 3,
    "test_ej1_inversa_de_cantor": 4,
}


def _cantor2_1(x, y):
    return (x + y) * (x + y + 1) // 2 + y


PARES = [(0, 0), (1, 0), (0, 1), (1, 1), (1, 4), (3, 2), (7, 0), (0, 9), (12, 5), (40, 33), (1000, 1)]


def test_ej1_primera_componente(nb):
    """cantor1_2_1 devuelve la primera componente del par."""
    f = nb.get("cantor1_2_1")
    for x, y in PARES:
        z = _cantor2_1(x, y)
        assert f(z) == x, f"cantor1_2_1({z}) debería ser {x} (z = cantor2_1({x},{y}))"


def test_ej1_segunda_componente(nb):
    """cantor1_2_2 devuelve la segunda componente del par."""
    f = nb.get("cantor1_2_2")
    for x, y in PARES:
        z = _cantor2_1(x, y)
        assert f(z) == y, f"cantor1_2_2({z}) debería ser {y} (z = cantor2_1({x},{y}))"


def test_ej1_inversa_de_cantor(nb):
    """Para todo z en 0..499, codificar lo decodificado devuelve z."""
    c1 = nb.get("cantor1_2_1")
    c2 = nb.get("cantor1_2_2")
    for z in range(500):
        x, y = c1(z), c2(z)
        assert isinstance(x, int) and isinstance(y, int), "Las componentes deben ser enteros (usa //, no /)"
        assert x >= 0 and y >= 0, f"Componentes negativas para z={z}"
        assert _cantor2_1(x, y) == z, f"cantor2_1(cantor1_2_1({z}), cantor1_2_2({z})) = {_cantor2_1(x, y)} != {z}"
