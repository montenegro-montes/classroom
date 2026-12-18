"""Carga segura de las definiciones de un notebook de prácticas.

Idea: los tests no ejecutan el notebook entero (algunas celdas tardan mucho,
imprimen miles de líneas o dibujan gráficas). Solo se ejecutan, en orden, las
sentencias de nivel superior que *definen* cosas:

- ``import`` / ``from ... import``
- ``def`` y ``class``
- asignaciones cuyo valor no llama a funciones (``graph = {...}``,
  ``W3 = ["RAI", ...]``), salvo unas pocas llamadas inocuas (``range``,
  ``list``...) y métodos para rellenar estructuras (``setdefault``,
  ``append``, ``update``...);
- bucles ``for`` y llamadas sueltas que solo usan esas mismas operaciones
  (p. ej. un ``for`` que rellena un grafo a partir de una lista de aristas);
- además, las asignaciones y bucles ``for`` que llaman a otras funciones
  (``BANCO = banco()``, ``D = {... km(a, b) ...}``), pero con un límite de
  tiempo por sentencia y un presupuesto total, para que una celda lenta
  (un torneo, un experimento largo) no bloquee la corrección.

Todo lo demás (llamadas sueltas, ``while``, ``if``, ``try``, prints,
``%timeit``, gráficas...) se ignora.
Si una celda tiene un error de sintaxis se salta entera y se anota, para que
el resto del notebook se pueda corregir igualmente.
"""

from __future__ import annotations

import ast
import contextlib
import glob
import io
import json
import os
import signal
import time
import unicodedata
import warnings
from dataclasses import dataclass, field

# Llamadas que se permiten en el lado derecho de una asignación global.
LLAMADAS_PERMITIDAS = {
    "range", "list", "dict", "set", "tuple", "frozenset", "sorted",
    "len", "str", "int", "float", "deque", "zip", "enumerate", "reversed",
}

# Métodos que se permiten (sirven para construir grafos y tablas).
METODOS_PERMITIDOS = {
    "setdefault", "append", "update", "add", "extend", "items", "keys",
    "values", "get", "copy", "insert",
}

# Tiempo máximo (s) para ejecutar cada sentencia de nivel superior.
TIEMPO_MAX_SENTENCIA = 5
# Tiempo total (s) para las sentencias de datos que llaman a funciones.
PRESUPUESTO_DATOS = 40


@dataclass
class NotebookCargado:
    ruta: str
    ns: dict
    celdas_con_error_sintaxis: list = field(default_factory=list)
    errores_ejecucion: list = field(default_factory=list)

    def tiene(self, nombre: str) -> bool:
        return nombre in self.ns

    def get(self, nombre: str):
        """Devuelve el objeto ``nombre`` definido en el notebook o falla con un
        mensaje claro para el alumno."""
        if nombre not in self.ns:
            msg = f"No encuentro '{nombre}' en el notebook. Revisa que la celda se llame exactamente así"
            if self.celdas_con_error_sintaxis:
                msg += (
                    f" (ojo: las celdas {self.celdas_con_error_sintaxis} tienen errores de sintaxis"
                    " y no se han podido cargar)"
                )
            raise AssertionError(msg + ".")
        return self.ns[nombre]


def _limpiar_magias(codigo: str) -> str:
    lineas = []
    for linea in codigo.splitlines():
        s = linea.lstrip()
        if s.startswith("%") or s.startswith("!"):
            lineas.append("")  # mantiene la numeración de líneas
        else:
            lineas.append(linea)
    return "\n".join(lineas)


def _llamadas_seguras(nodo: ast.AST) -> bool:
    for sub in ast.walk(nodo):
        if isinstance(sub, ast.Call):
            f = sub.func
            if isinstance(f, ast.Name) and f.id in LLAMADAS_PERMITIDAS:
                continue
            if isinstance(f, ast.Attribute) and f.attr in METODOS_PERMITIDOS:
                continue
            return False
        if isinstance(sub, (ast.Await, ast.Yield, ast.YieldFrom)):
            return False
    return True


def _es_definicion(nodo: ast.stmt) -> bool:
    if isinstance(nodo, (ast.Import, ast.ImportFrom, ast.FunctionDef,
                         ast.AsyncFunctionDef, ast.ClassDef)):
        return True
    if isinstance(nodo, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        valor = nodo.value
        return valor is not None and _llamadas_seguras(nodo)
    if isinstance(nodo, ast.Expr):
        # p. ej. grafo.setdefault('A', {}) ; pero no print(...) ni f(...)
        return isinstance(nodo.value, ast.Call) and _llamadas_seguras(nodo)
    if isinstance(nodo, ast.For):
        return not nodo.orelse and _llamadas_seguras(nodo) and all(
            isinstance(n, (ast.Assign, ast.AugAssign, ast.Expr, ast.For, ast.If))
            for n in nodo.body
        )
    return False


def _es_dato(nodo: ast.stmt) -> bool:
    """Asignación o for que llama a funciones del notebook (se ejecuta con límite)."""
    if isinstance(nodo, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        return nodo.value is not None
    if isinstance(nodo, ast.For):
        return not nodo.orelse
    return False


class _TiempoAgotado(Exception):
    pass


@contextlib.contextmanager
def _limite_tiempo(segundos):
    """Corta una sentencia que tarde demasiado (solo en Linux/macOS)."""
    if not hasattr(signal, "setitimer"):
        yield
        return

    def _alarma(signum, frame):
        raise _TiempoAgotado(f"más de {segundos} s")

    # Si ya había una alarma (p. ej. la de pytest-timeout) se respeta y se
    # restaura al terminar.
    restante_previo, _ = signal.getitimer(signal.ITIMER_REAL)
    inicio = time.monotonic()
    anterior = signal.signal(signal.SIGALRM, _alarma)
    limite = segundos if not restante_previo else min(segundos, restante_previo)
    signal.setitimer(signal.ITIMER_REAL, limite)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, anterior)
        if restante_previo:
            quedan = max(restante_previo - (time.monotonic() - inicio), 0.001)
            signal.setitimer(signal.ITIMER_REAL, quedan)


def cargar_notebook(ruta: str) -> NotebookCargado:
    with open(ruta, encoding="utf-8") as fh:
        nb = json.load(fh)

    os.environ.setdefault("MPLBACKEND", "Agg")  # las gráficas no se muestran
    ns: dict = {"__name__": "notebook_alumno"}
    cargado = NotebookCargado(ruta=ruta, ns=ns)
    presupuesto = PRESUPUESTO_DATOS

    for idx, celda in enumerate(nb.get("cells", [])):
        if celda.get("cell_type") != "code":
            continue
        fuente = celda.get("source", "")
        if isinstance(fuente, list):
            fuente = "".join(fuente)
        codigo = _limpiar_magias(fuente)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                arbol = ast.parse(codigo)
        except SyntaxError:
            cargado.celdas_con_error_sintaxis.append(idx)
            continue

        for nodo in arbol.body:
            limite = TIEMPO_MAX_SENTENCIA
            if not _es_definicion(nodo):
                if not _es_dato(nodo) or presupuesto <= 0:
                    continue
                limite = min(TIEMPO_MAX_SENTENCIA, presupuesto)
            modulo = ast.Module(body=[nodo], type_ignores=[])
            inicio = time.monotonic()
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    codigo_obj = compile(modulo, f"<celda {idx}>", "exec")
                with silencio(), _limite_tiempo(limite):
                    exec(codigo_obj, ns)
            except BaseException as exc:  # p. ej. un import que no está instalado
                if isinstance(exc, KeyboardInterrupt):
                    raise
                cargado.errores_ejecucion.append((idx, repr(exc)))
            if not _es_definicion(nodo):
                presupuesto -= time.monotonic() - inicio

    return cargado


def _nfc(texto: str) -> str:
    return unicodedata.normalize("NFC", texto)


def buscar_notebook(patron: str, raiz: str | None = None) -> str:
    """Busca el notebook de la práctica.

    Orden: variable de entorno ``NOTEBOOK``; si no, el primer ``.ipynb`` bajo
    ``raiz`` (por defecto el directorio actual) cuyo nombre contiene
    ``patron`` (p. ej. ``"4.1"``). Se ignoran checkpoints y la carpeta de
    autocorrección.
    """
    ruta = os.environ.get("NOTEBOOK")
    if ruta:
        return ruta
    raiz = raiz or os.getcwd()
    candidatos = []
    for f in glob.glob(os.path.join(raiz, "**", "*.ipynb"), recursive=True):
        if ".ipynb_checkpoints" in f or "Autocorreccion" in f or "/_fia/" in f:
            continue
        if _nfc(patron) in _nfc(os.path.basename(f)):
            candidatos.append(f)
    if not candidatos:
        raise FileNotFoundError(
            f"No encuentro ningún notebook cuyo nombre contenga '{patron}' en {raiz}."
            " No cambies el nombre del fichero de la práctica."
        )
    return sorted(candidatos, key=len)[0]


@contextlib.contextmanager
def silencio():
    """Descarta lo que imprima el código del alumno (los algoritmos de las
    prácticas imprimen la frontera en cada paso)."""
    with contextlib.redirect_stdout(io.StringIO()):
        yield
