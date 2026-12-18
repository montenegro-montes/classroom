import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fia_autograder import buscar_notebook, cargar_notebook  # noqa: E402


@pytest.fixture(scope="module")
def nb(request):
    """Notebook del alumno ya cargado. Cada fichero de tests define PATRON
    (parte del nombre del notebook, p. ej. "4.1")."""
    patron = getattr(request.module, "PATRON")
    raiz = os.environ.get("RAIZ_ENTREGA")  # por defecto, el directorio actual
    return cargar_notebook(buscar_notebook(patron, raiz))
