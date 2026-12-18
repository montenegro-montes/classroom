"""Práctica 3.1 - CSP.

Contrato (funciones que debe dejar definidas el notebook):
    mapa_espana() -> dict {comunidad: color} con colores 'red', 'green', 'blue'
    criptoaritmetica_send_more_money() -> dict {letra: dígito}
    criptoaritmetica_two_two_four() -> dict {letra: dígito}
    solve_schedule() -> dict {asignatura: hora (1..6)}
    puzzle_logico() -> lista con todas las soluciones del puzzle de la cebra
"""

import pytest

from fia_autograder import silencio

PATRON = "3.1"

PUNTOS = {
    "test_mapa_espana": 3,
    "test_send_more_money": 1.5,
    "test_two_two_four": 1.5,
    "test_horario": 1.5,
    "test_cebra_restricciones": 1,
    "test_cebra_solucion_unica": 1,
    "test_cebra_respuesta": 0.5,
}

COMUNIDADES = [
    "Galicia", "Asturias", "Cantabria", "PaisVasco", "Navarra", "LaRioja",
    "Aragon", "Cataluna", "CastillaLeon", "Madrid", "CastillaLaMancha",
    "Valencia", "Murcia", "Extremadura", "Andalucia", "Baleares", "Canarias",
]

FRONTERAS = [
    ("Galicia", "Asturias"), ("Galicia", "CastillaLeon"),
    ("Asturias", "Cantabria"), ("Asturias", "CastillaLeon"),
    ("Cantabria", "PaisVasco"), ("Cantabria", "CastillaLeon"),
    ("PaisVasco", "Navarra"), ("PaisVasco", "LaRioja"), ("PaisVasco", "CastillaLeon"),
    ("Navarra", "LaRioja"), ("Navarra", "Aragon"),
    ("LaRioja", "Aragon"), ("LaRioja", "CastillaLeon"),
    ("Aragon", "Cataluna"), ("Aragon", "Valencia"), ("Aragon", "CastillaLaMancha"),
    ("Aragon", "CastillaLeon"),
    ("Cataluna", "Valencia"),
    ("CastillaLeon", "Madrid"), ("CastillaLeon", "CastillaLaMancha"), ("CastillaLeon", "Extremadura"),
    ("Madrid", "CastillaLaMancha"),
    ("CastillaLaMancha", "Valencia"), ("CastillaLaMancha", "Murcia"),
    ("CastillaLaMancha", "Andalucia"), ("CastillaLaMancha", "Extremadura"),
    ("Valencia", "Murcia"),
    ("Murcia", "Andalucia"),
    ("Extremadura", "Andalucia"),
]


def _llamar(nb, nombre):
    f = nb.get(nombre)
    with silencio():
        r = f()
    assert r is not None, f"{nombre}() no devuelve nada: añade un return con la solución"
    return r


# ---------------------------------------------------------------- mapa España
def test_mapa_espana(nb):
    """Las 17 comunidades, solo 3 colores y colindantes con colores distintos."""
    sol = _llamar(nb, "mapa_espana")
    faltan = set(COMUNIDADES) - set(sol)
    assert not faltan, f"Faltan comunidades (o están mal escritas): {sorted(faltan)}"
    colores = set(sol[c] for c in COMUNIDADES)
    assert colores <= {"red", "green", "blue"}, f"Solo se pueden usar red, green y blue; usas {colores}"
    malas = [(a, b) for a, b in FRONTERAS if sol[a] == sol[b]]
    assert not malas, f"Comunidades vecinas con el mismo color: {malas}"


# ---------------------------------------------------------- criptoaritmética
def _numero(sol, palabra):
    return int("".join(str(sol[letra]) for letra in palabra))


def _comprueba_cripto(sol, sumandos, resultado):
    letras = set("".join(sumandos) + resultado)
    faltan = letras - set(sol)
    assert not faltan, f"Faltan letras en la solución: {sorted(faltan)}"
    valores = [sol[letra] for letra in letras]
    assert all(isinstance(v, int) and 0 <= v <= 9 for v in valores), "Cada letra debe ser un dígito 0-9"
    assert len(set(valores)) == len(valores), "Letras distintas deben tener dígitos distintos"
    suma = sum(_numero(sol, p) for p in sumandos)
    assert suma == _numero(sol, resultado), (
        f"{' + '.join(str(_numero(sol, p)) for p in sumandos)} = {suma} != {_numero(sol, resultado)}"
    )


def test_send_more_money(nb):
    """SEND + MORE = MONEY."""
    _comprueba_cripto(_llamar(nb, "criptoaritmetica_send_more_money"), ["SEND", "MORE"], "MONEY")


def test_two_two_four(nb):
    """TWO + TWO = FOUR."""
    _comprueba_cripto(_llamar(nb, "criptoaritmetica_two_two_four"), ["TWO", "TWO"], "FOUR")


# ------------------------------------------------------------------- horario
ASIGNATURAS = ["Lengua", "Inglés", "Matemáticas", "Física", "Filosofía", "Biología"]


def test_horario(nb):
    """El horario cumple todas las restricciones del enunciado."""
    sol = _llamar(nb, "solve_schedule")
    faltan = set(ASIGNATURAS) - set(sol)
    assert not faltan, f"Faltan asignaturas (o están mal escritas): {sorted(faltan)}"
    horas = [sol[a] for a in ASIGNATURAS]
    assert sorted(horas) == [1, 2, 3, 4, 5, 6], f"Cada hora 1..6 debe tener una asignatura: {sol}"
    assert abs(sol["Lengua"] - sol["Inglés"]) != 1, "Lengua e Inglés no pueden ser adyacentes"
    assert sol["Matemáticas"] not in (1, 6), "Matemáticas no puede ir a primera ni a última hora"
    assert sol["Física"] > sol["Matemáticas"], "Física debe ir después de Matemáticas"
    assert sol["Filosofía"] in (2, 4), "Filosofía solo puede ir a 2ª o 4ª hora"


# --------------------------------------------------------------------- cebra
def _vecinos(a, b):
    return abs(a - b) == 1


RESTRICCIONES_CEBRA = {
    "R1": lambda s: s["noruego"] == 1,
    "R2": lambda s: _vecinos(s["noruego"], s["azul"]),
    "R3": lambda s: s["leche"] == 3,
    "R4": lambda s: s["inglés"] == s["rojo"],
    "R5": lambda s: s["verde"] == s["café"],
    "R6": lambda s: s["amarillo"] == s["Kools"],
    "R7": lambda s: s["blanco"] == s["verde"] + 1,
    "R8": lambda s: s["español"] == s["perro"],
    "R9": lambda s: s["ucraniano"] == s["té"],
    "R10": lambda s: s["japonés"] == s["Cravens"],
    "R11": lambda s: s["Old Golds"] == s["caracol"],
    "R12": lambda s: s["Gitanes"] == s["vino"],
    "R13": lambda s: _vecinos(s["Chesterfields"], s["reno"]),
    "R14": lambda s: _vecinos(s["Kools"], s["caballo"]),
}


@pytest.fixture(scope="module")
def soluciones_cebra(nb):
    sols = _llamar(nb, "puzzle_logico")
    return list(sols)


def test_cebra_restricciones(nb, soluciones_cebra):
    """Todas las soluciones devueltas cumplen las 14 restricciones."""
    assert soluciones_cebra, "puzzle_logico() no devuelve ninguna solución"
    for sol in soluciones_cebra:
        for nombre, r in RESTRICCIONES_CEBRA.items():
            assert r(sol), f"Hay una solución que no cumple {nombre}"


def test_cebra_solucion_unica(nb, soluciones_cebra):
    """Con las 14 restricciones el puzzle tiene una única solución."""
    assert len(soluciones_cebra) == 1, (
        f"Salen {len(soluciones_cebra)} soluciones: falta alguna restricción o alguna es incorrecta"
    )


def test_cebra_respuesta(nb, soluciones_cebra):
    """El japonés tiene la cebra y el noruego bebe agua (en todas las soluciones)."""
    assert len(soluciones_cebra) >= 1
    for sol in soluciones_cebra:
        assert sol["cebra"] == sol["japonés"], "Hay soluciones en las que la cebra no es del japonés"
        assert sol["agua"] == sol["noruego"], "Hay soluciones en las que el agua no la bebe el noruego"
