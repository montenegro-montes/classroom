"""Práctica 6.2 - Multiagente (tres en raya).

Contrato: la clase TicTacToeGame y las funciones minimax_search y
alpha_beta_search del notebook.
    utility(state, player) -> 1 si gana `player`, -1 si pierde, 0 en empate.
Además, "revise el código": result(state, action) debe colocar la ficha del
jugador al que le toca en `state` (no en el tablero de la partida), y alfa-beta
debe evaluar los estados terminales desde el punto de vista del jugador que
inició la búsqueda.
"""

from fia_autograder import silencio

PATRON = "6.2"

# Lo que ve el alumno en la issue de la nota (sin dar pistas de los fallos).
ETIQUETAS = {
    "test_utility": "utility",
    "test_result_usa_el_estado": "revisión del código",
    "test_minimax_gana_si_puede": "minimax gana si puede",
    "test_minimax_bloquea": "minimax bloquea al rival",
    "test_alfabeta_gana_y_bloquea": "alfa-beta gana y bloquea",
    "test_partidas": "partidas completas",
}
SIN_MENSAJE = ["test_result_usa_el_estado", "test_minimax_bloquea", "test_alfabeta_gana_y_bloquea", "test_partidas"]

PUNTOS = {
    "test_utility": 2.5,
    "test_result_usa_el_estado": 1.5,
    "test_minimax_gana_si_puede": 1,
    "test_minimax_bloquea": 1.5,
    "test_alfabeta_gana_y_bloquea": 1.5,
    "test_partidas": 2,
}

_ = " "


def _tab(filas):
    return [list(f) for f in filas]


def _juego(nb, estado=None):
    G = nb.get("TicTacToeGame")
    with silencio():
        return G(_tab(estado) if estado else None)


def test_utility(nb):
    """+1 si gana el jugador, -1 si gana el rival, 0 si es empate."""
    g = _juego(nb)
    gana_x = _tab(["XXX", "OO ", "   "])
    gana_o = _tab(["OOO", "XX ", "X  "])
    empate = _tab(["XOX", "XOO", "OXX"])
    assert g.utility(gana_x, "X") == 1, "Si gana X, utility(state, 'X') debe ser 1"
    assert g.utility(gana_x, "O") == -1, "Si gana X, utility(state, 'O') debe ser -1"
    assert g.utility(gana_o, "O") == 1
    assert g.utility(gana_o, "X") == -1
    assert g.utility(empate, "X") == 0 and g.utility(empate, "O") == 0, "En empate utility debe ser 0"


def test_result_usa_el_estado(nb):
    """result() pone la ficha del jugador al que le toca en el estado que recibe."""
    g = _juego(nb)  # tablero de la partida vacío: ahí le tocaría a X
    estado = _tab(["X  ", "   ", "   "])  # aquí le toca a O
    nuevo = g.result(estado, (1, 1))
    assert nuevo[1][1] == "O", "En este estado le toca a O: result() debe mirar el estado que recibe, no self.state"
    assert estado[1][1] == " ", "result() no debe modificar el estado original"


def _mueve(nb, buscador, filas):
    g = _juego(nb, filas)
    f = nb.get(buscador)
    with silencio():
        return tuple(f(g, g.state))


GANA = ["   ", "OO ", "XX "]          # le toca a X: gana en (2, 2) (y si no, pierde)
BLOQUEA = ["X  ", "OO ", "X  "]       # le toca a X y debe tapar (1, 2)


def test_minimax_gana_si_puede(nb):
    assert _mueve(nb, "minimax_search", GANA) == (2, 2), "Con XX_ minimax debe ganar en (2, 2)"


def test_minimax_bloquea(nb):
    assert _mueve(nb, "minimax_search", BLOQUEA) == (1, 2), "minimax debe bloquear la jugada ganadora de O en (1, 2)"


def test_alfabeta_gana_y_bloquea(nb):
    assert _mueve(nb, "alpha_beta_search", GANA) == (2, 2), "alfa-beta debe ganar en (2, 2)"
    assert _mueve(nb, "alpha_beta_search", BLOQUEA) == (1, 2), "alfa-beta debe bloquear en (1, 2)"


def _primera_libre(game, state):
    """Rival torpe: juega en la primera casilla libre."""
    return game.actions(state)[0]


def _partida(nb, buscador_x, buscador_o, inicio=None):
    g = _juego(nb, inicio)
    fx = nb.get(buscador_x) if isinstance(buscador_x, str) else buscador_x
    fo = nb.get(buscador_o) if isinstance(buscador_o, str) else buscador_o
    with silencio():
        for _turno in range(9):
            if g.game_over():
                break
            f = fx if g.to_move(g.state) == "X" else fo
            g.setMove(f(g, g.state))
        return g.winner()


def test_partidas(nb):
    """minimax y alfa-beta ganan a un rival torpe y empatan entre ellos."""
    for nombre in ["minimax_search", "alpha_beta_search"]:
        assert _partida(nb, nombre, _primera_libre) == "X", f"{nombre} con X debe ganar a un rival que juega en la primera casilla libre"
        assert _partida(nb, _primera_libre, nombre) == "O", f"{nombre} con O debe ganar a un rival que juega en la primera casilla libre"
    inicio = ["   ", " X ", "   "]  # X empieza en el centro
    assert _partida(nb, "minimax_search", "minimax_search", inicio) is None, "Con minimax en los dos bandos la partida debe ser empate"
    assert _partida(nb, "alpha_beta_search", "alpha_beta_search", inicio) is None, "Con alfa-beta en los dos bandos la partida debe ser empate"
