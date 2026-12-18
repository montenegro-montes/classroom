"""Ejecuta los tests de una práctica y calcula la nota (sobre 10)."""

import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from .puntos import fichero_tests, leer_puntos

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def evaluar(practica, notebook=None, raiz=None, tiempo_max=600):
    """Devuelve {test: (aprobado, puntos_obtenidos, puntos_max, mensaje)} o
    None si los tests no han podido ejecutarse.

    notebook: ruta a un .ipynb concreto; raiz: carpeta donde buscarlo.
    """
    puntos = leer_puntos(practica)
    env = dict(os.environ)
    env.pop("NOTEBOOK", None)
    env.pop("RAIZ_ENTREGA", None)
    if notebook:
        env["NOTEBOOK"] = os.path.abspath(notebook)
    env["RAIZ_ENTREGA"] = os.path.abspath(raiz or os.getcwd())
    with tempfile.TemporaryDirectory() as tmp:
        xml = os.path.join(tmp, "r.xml")
        cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--timeout", "120",
               f"--junitxml={xml}", fichero_tests(practica)]
        try:
            subprocess.run(cmd, cwd=AQUI, env=env, capture_output=True, timeout=tiempo_max)
        except subprocess.TimeoutExpired:
            return None
        if not os.path.exists(xml):
            return None
        casos = {c.get("name"): c for c in ET.parse(xml).getroot().iter("testcase")}

    resultado = {}
    for test, pmax in puntos.items():
        caso = casos.get(test)
        mensaje = ""
        ok = caso is not None
        if caso is not None:
            for etiqueta in ("failure", "error", "skipped"):
                e = caso.find(etiqueta)
                if e is not None:
                    ok = False
                    mensaje = (e.get("message") or "").strip()
                    break
        else:
            mensaje = "el test no se ha ejecutado"
        resultado[test] = (ok, pmax if ok else 0, pmax, _limpiar(mensaje))
    return resultado


def _limpiar(mensaje):
    """Deja solo la primera línea útil del mensaje de pytest."""
    if not mensaje:
        return ""
    linea = mensaje.splitlines()[0]
    for prefijo in ("AssertionError: ", "assert "):
        if linea.startswith(prefijo):
            linea = linea[len(prefijo):]
    return linea[:200]


def nota(resultado):
    return round(sum(r[1] for r in resultado.values()), 2)
