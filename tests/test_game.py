from battleship.game import Game
from battleship.board import ShotResult

def test_game_starts_and_ends():
    g = Game(size=6, seed=123)
    ended = False
    for r in range(g.size):
        for c in range(g.size):
            res = g.fire_player(r, c)
            assert res in {ShotResult.MISS, ShotResult.HIT, ShotResult.SUNK, ShotResult.REPEAT, ShotResult.INVALID}
            if g.cpu.all_sunk():
                ended = True
                break
        if ended:
            break
    assert ended
    assert g.is_over()
