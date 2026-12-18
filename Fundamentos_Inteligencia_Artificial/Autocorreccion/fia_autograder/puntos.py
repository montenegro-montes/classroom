"""Lee la tabla PUNTOS de un fichero de tests sin importarlo."""

import ast
import os

TESTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests")

PRACTICAS = ["2.1", "2.1m", "2.2", "2.2m", "2.3", "3.1", "3.3", "3.4", "4.1", "4.2", "5.1", "5.2", "6.1", "6.2", "6.3", "7.2"]


def fichero_tests(practica: str) -> str:
    return os.path.join(TESTS, f"test_p{practica.replace('.', '_')}.py")


def _leer(practica: str, nombre: str, defecto=None):
    with open(fichero_tests(practica), encoding="utf-8") as fh:
        arbol = ast.parse(fh.read())
    for nodo in arbol.body:
        if isinstance(nodo, ast.Assign) and any(getattr(t, "id", None) == nombre for t in nodo.targets):
            return ast.literal_eval(nodo.value)
    if defecto is not None:
        return defecto
    raise ValueError(f"{practica}: no hay {nombre} en el fichero de tests")


def leer_patron(practica: str) -> str:
    """Parte del nombre del notebook que identifica la práctica."""
    return _leer(practica, "PATRON")


def leer_puntos(practica: str) -> dict:
    """Devuelve {nombre_test: puntos} (sobre 10) en el orden del fichero."""
    return _leer(practica, "PUNTOS")


def leer_publico(practica: str):
    """Lo que se puede enseñar al alumno: (etiquetas, tests_sin_mensaje).

    ETIQUETAS = {test: "nombre que ve el alumno"} y SIN_MENSAJE = [tests cuyo
    mensaje de error daría la solución]; las dos son opcionales.
    """
    return _leer(practica, "ETIQUETAS", {}), set(_leer(practica, "SIN_MENSAJE", []))
