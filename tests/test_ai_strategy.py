import pytest
from battleship.game import Game
from battleship.board import ShotResult

def test_ai_targets_neighbors_and_extends_line():
    g = Game(size=6, seed=1)
    g._update_after_cpu_shot((1, 1), ShotResult.HIT)
    assert {(0,1), (2,1), (1,0), (1,2)}.issubset(set(g.cpu_targets))

    g._update_after_cpu_shot((1, 2), ShotResult.HIT)
    assert g.cpu_line_dir in {(0, 1), (0, -1)}

    cand = g._choose_cpu_shot()
    assert cand in {(1, 0), (1, 3)}
