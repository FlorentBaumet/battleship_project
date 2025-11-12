import pytest
from battleship.board import Board, ShotResult
from battleship.ships import ShipSpec

def test_place_and_shoot():
    b = Board(size=5)
    assert b.place_ship(ShipSpec("Test", 2), (0,0), True)
    assert not b.place_ship(ShipSpec("Collide", 2), (0,1), False)
    assert b.shoot((0,0)) in {ShotResult.HIT, ShotResult.SUNK}
    assert b.shoot((9,9)) == ShotResult.INVALID
    assert b.shoot((4,4)) == ShotResult.MISS
    assert b.shoot((4,4)) == ShotResult.REPEAT

def test_all_sunk():
    b = Board(size=3)
    b.place_ship(ShipSpec("X", 2), (0,0), True)
    assert b.shoot((0,0)) == ShotResult.HIT
    assert not b.all_sunk()
    assert b.shoot((0,1)) in {ShotResult.HIT, ShotResult.SUNK}
    assert b.all_sunk()
