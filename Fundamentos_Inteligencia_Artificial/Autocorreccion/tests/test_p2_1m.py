"""Práctica 2.1 (mejorada) - Codificaciones y programas WHILE.

Nivel 2: d(x), cantor1_2_1(x), cantor1_2_2(x).
Nivel 3: longitud_god(z), degod(z, k).
Nivel 5: MIS_PROGRAMAS con los retos resta, producto, es_cero y menor_igual.
Pregunta 7.2: parece_infinito(S).
"""

import random
import re
import time

PATRON = "2.1 (mejorada)"

PUNTOS = {
    "test_n2_diagonal": 1,
    "test_n2_diagonal_rapida": 0.5,
    "test_n2_decantor": 1.5,
    "test_n3_godel": 2,
    "test_n5_resta": 1,
    "test_n5_producto": 1,
    "test_n5_es_cero": 1,
    "test_n5_menor_igual": 1,
    "test_p72_parece_infinito": 1,
}


def _c2(x, y):
    return (x + y) * (x + y + 1) // 2 + y


def _ck(*a):
    return a[0] if len(a) == 1 else _c2(a[0], _ck(*a[1:]))


def _god(*a):
    return 0 if not a else _c2(len(a) - 1, _ck(*a)) + 1


def test_n2_diagonal(nb):
    """d(x) es la diagonal en la que está x."""
    d = nb.get("d")
    for x in range(40):
        for y in range(40):
            z = _c2(x, y)
            assert d(z) == x + y, f"d({z}) debería ser {x + y}"


def test_n2_diagonal_rapida(nb):
    """d(10**40) en menos de un segundo."""
    d = nb.get("d")
    x, y = 10**20 + 7, 3 * 10**19 + 1
    t = time.perf_counter()
    r = d(_c2(x, y))
    assert time.perf_counter() - t < 1, "d con números grandes tarda demasiado: usa math.isqrt como en la pista"
    assert r == x + y, "d no da la diagonal correcta con números grandes"


def test_n2_decantor(nb):
    """cantor1_2_1 y cantor1_2_2 deshacen cantor2_1."""
    f1, f2 = nb.get("cantor1_2_1"), nb.get("cantor1_2_2")
    pares = [(x, y) for x in range(30) for y in range(30)] + [(1000, 1), (3, 5000), (12345, 678)]
    for x, y in pares:
        z = _c2(x, y)
        assert (f1(z), f2(z)) == (x, y), f"{z} debería decodificarse como ({x}, {y})"


def test_n3_godel(nb):
    """longitud_god y degod deshacen god."""
    lon, deg = nb.get("longitud_god"), nb.get("degod")
    assert lon(0) == 0, "longitud_god(0) debería ser 0 (lista vacía)"
    rnd = random.Random(21)
    listas = [[0], [5], [1, 2], [0, 0, 0], [3, 1, 4], [7, 0, 2], [2, 0, 1, 3]] + \
             [[rnd.randint(0, 6) for _ in range(rnd.randint(1, 4))] for _ in range(150)]
    for lst in listas:
        z = _god(*lst)
        assert lon(z) == len(lst), f"longitud_god(god{tuple(lst)}) debería ser {len(lst)}"
        got = [deg(z, k) for k in range(1, len(lst) + 1)]
        assert got == lst, f"degod con god{tuple(lst)} da {got}"


# ---- intérprete WHILE propio (el mismo lenguaje que el notebook) ----
_LINEA = [
    (re.compile(r"X(\d+)\s*:=\s*0$"), lambda m: [0, int(m[1])]),
    (re.compile(r"X(\d+)\s*:=\s*X(\d+)\s*\+\s*1$"), lambda m: [2, int(m[1]), int(m[2])]),
    (re.compile(r"X(\d+)\s*:=\s*X(\d+)\s*-\s*1$"), lambda m: [3, int(m[1]), int(m[2])]),
    (re.compile(r"X(\d+)\s*:=\s*X(\d+)$"), lambda m: [1, int(m[1]), int(m[2])]),
]
_WHILE = re.compile(r"while\s*\(?\s*X(\d+)\s*!=\s*0\s*\)?\s*do$")


def _parse(texto):
    lineas = [l.split("#")[0].strip().rstrip(";") for l in texto.strip().splitlines()]
    lineas = [l for l in lineas if l]

    def bloque(pos):
        S = []
        while pos < len(lineas) and lineas[pos] != "od":
            m = _WHILE.match(lineas[pos])
            if m:
                cuerpo, pos = bloque(pos + 1)
                assert pos < len(lineas), "falta 'od'"
                S.append([4, int(m[1]), cuerpo])
                pos += 1
                continue
            for patron, crear in _LINEA:
                m = patron.match(lineas[pos])
                if m:
                    S.append(crear(m))
                    break
            else:
                raise AssertionError(f"línea no reconocida: {lineas[pos]!r}")
            pos += 1
        return S, pos

    S, pos = bloque(0)
    assert pos == len(lineas), "'od' sin 'while'"
    return S


class _NoTermina(Exception):
    pass


def _ejecutar(S, entradas, max_pasos=300_000):
    X = {i: v for i, v in enumerate(entradas, 1)}
    pasos = [0]

    def run(S):
        for s in S:
            pasos[0] += 1
            if pasos[0] > max_pasos:
                raise _NoTermina
            op = s[0]
            if op == 0:
                X[s[1]] = 0
            elif op == 1:
                X[s[1]] = X.get(s[2], 0)
            elif op == 2:
                X[s[1]] = X.get(s[2], 0) + 1
            elif op == 3:
                X[s[1]] = max(0, X.get(s[2], 0) - 1)
            else:
                while X.get(s[1], 0) != 0:
                    pasos[0] += 1
                    if pasos[0] > max_pasos:
                        raise _NoTermina
                    run(s[2])

    run(S)
    return X.get(1, 0)


def _reto(nb, nombre, n_ent, esperado):
    progs = nb.get("MIS_PROGRAMAS")
    assert nombre in progs, f"falta el programa '{nombre}' en MIS_PROGRAMAS"
    S = _parse(progs[nombre])
    if n_ent == 1:
        casos = [(a,) for a in list(range(10)) + [15, 23]]
    else:
        casos = [(a, b) for a in range(8) for b in range(8)] + [(12, 9), (9, 12), (15, 15), (20, 3)]
    for c in casos:
        try:
            r = _ejecutar(S, list(c))
        except _NoTermina:
            raise AssertionError(f"{nombre}: con la entrada {c} no termina")
        assert r == esperado(*c), f"{nombre}: con la entrada {c} da {r} y debería dar {esperado(*c)}"


def test_n5_resta(nb):
    _reto(nb, "resta", 2, lambda a, b: max(0, a - b))


def test_n5_producto(nb):
    _reto(nb, "producto", 2, lambda a, b: a * b)


def test_n5_es_cero(nb):
    _reto(nb, "es_cero", 1, lambda a: 1 if a == 0 else 0)


def test_n5_menor_igual(nb):
    _reto(nb, "menor_igual", 2, lambda a, b: 1 if a <= b else 0)


def test_p72_parece_infinito(nb):
    """parece_infinito detecta un while cuyo cuerpo no asigna su variable."""
    f = nb.get("parece_infinito")
    si = [
        "while X2 != 0 do\nX1 := X1 + 1\nod",
        "X3 := X3 + 1\nwhile X3 != 0 do\nX1 := X2\nod",
        "X1 := 0\nwhile X2 != 0 do\nX2 := X2 - 1\nwhile X1 != 0 do\nX3 := X3 + 1\nod\nod",
        "while X2 != 0 do\nwhile X3 != 0 do\nX3 := X3 - 1\nod\nod",
    ]
    no = [
        "X1 := X2 + 1",
        "while X2 != 0 do\nX1 := X1 + 1\nX2 := X2 - 1\nod",
        "while X2 != 0 do\nwhile X1 != 0 do\nX1 := X1 - 1\nX2 := 0\nod\nX2 := X2 - 1\nod",
        "while X2 != 0 do\nX2 := X2\nod",
        "",
    ]
    for t in si:
        assert f(_parse(t)), "no detecta un while cuyo cuerpo no asigna su variable"
    for t in no:
        assert not f(_parse(t)), "dice True en un programa en el que todos los while asignan su variable"
