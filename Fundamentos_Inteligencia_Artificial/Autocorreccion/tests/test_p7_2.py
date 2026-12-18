"""Práctica 7.2 - TSP de Andalucía y curvas de convergencia.

Contrato:
    tsp_optimo_capitales() -> (ruta, km) óptima por fuerza bruta (8 capitales).
    hill_climbing_primera_mejora(ruta) -> (ruta, curva)
    reinas_con_reinicios(n, max_reinicios=50) -> lista con 0 ataques o None.
"""

import itertools
import random

from fia_autograder import silencio

PATRON = "7.2"

PUNTOS = {
    "test_tsp_optimo_capitales": 3,
    "test_primera_mejora_ruta_valida": 1.5,
    "test_primera_mejora_optimo_local": 2.5,
    "test_reinas_con_reinicios": 3,
}

CAPITALES = ["Almería", "Cádiz", "Córdoba", "Granada", "Huelva", "Jaén", "Málaga", "Sevilla"]


def test_tsp_optimo_capitales(nb):
    longitud = nb.get("longitud")
    with silencio():
        ruta, km = nb.get("tsp_optimo_capitales")()
    assert ruta and sorted(ruta) == sorted(CAPITALES), "La ruta debe pasar una vez por cada capital"
    opt = min(longitud([CAPITALES[0], *p]) for p in itertools.permutations(CAPITALES[1:]))
    assert abs(longitud(list(ruta)) - opt) < 1e-6, f"La ruta óptima mide {opt:.0f} km, la tuya {longitud(list(ruta)):.0f}"
    assert abs(km - opt) < 1e-6, "Los km devueltos no coinciden con los de la ruta"


def _hc(nb, semilla):
    nombres = nb.get("NOMBRES")
    inicio = random.Random(semilla).sample(nombres, len(nombres))
    with silencio():
        return inicio, nb.get("hill_climbing_primera_mejora")(list(inicio))


def test_primera_mejora_ruta_valida(nb):
    longitud = nb.get("longitud")
    for semilla in (1, 2):
        inicio, (ruta, curva) = _hc(nb, semilla)
        assert sorted(ruta) == sorted(inicio), "La ruta debe ser una permutación de las ciudades"
        assert all(b <= a + 1e-9 for a, b in zip(curva, curva[1:])), "La curva de hill climbing no puede subir"
        assert abs(curva[-1] - longitud(ruta)) < 1e-6 and len(curva) > 1


def test_primera_mejora_optimo_local(nb):
    """Al terminar no queda ningún vecino 2-opt mejor."""
    longitud, vecino = nb.get("longitud"), nb.get("vecino_2opt")
    for semilla in (1, 2):
        _, (ruta, _) = _hc(nb, semilla)
        l = longitud(ruta)
        for i in range(1, len(ruta) - 1):
            for j in range(i + 1, len(ruta)):
                assert longitud(vecino(ruta, i, j)) >= l - 1e-9, "Queda un vecino 2-opt que mejora: no es un óptimo local"


def test_reinas_con_reinicios(nb):
    ataques = nb.get("ataques")
    f = nb.get("reinas_con_reinicios")
    for n in (8, 12):
        with silencio():
            s = f(n, 200)
        assert s is not None, f"reinas_con_reinicios({n}) no encuentra solución"
        assert len(s) == n and ataques(list(s)) == 0, f"La solución para {n} reinas tiene ataques"
