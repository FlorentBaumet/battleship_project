from __future__ import annotations
from dataclasses import dataclass
from enum import Enum, auto
from typing import List, Tuple, Dict, Iterable
import random

Coordinate = Tuple[int, int]

class ShotResult(Enum):
    MISS = auto()
    HIT = auto()
    SUNK = auto()
    REPEAT = auto()
    INVALID = auto()

@dataclass(frozen=True)
class ShipSpec:
    name: str
    size: int

@dataclass
class Ship:
    spec: ShipSpec
    coordinates: List[Coordinate]

    def is_sunk(self, hits: Iterable[Coordinate]) -> bool:
        return all(c in hits for c in self.coordinates)

class Board:
    def __init__(self, size: int = 10, rng: random.Random | None = None):
        self.size = size
        self.rng = rng or random.Random()
        self.ships: List[Ship] = []
        self.shots: Dict[Coordinate, bool] = {}

    def in_bounds(self, c: Coordinate) -> bool:
        r, col = c
        return 0 <= r < self.size and 0 <= col < self.size

    def _coords_for(self, start: Coordinate, size: int, horizontal: bool) -> List[Coordinate]:
        r, c = start
        return [(r, c+i) for i in range(size)] if horizontal else [(r+i, c) for i in range(size)]

    def _free(self, coords: Iterable[Coordinate]) -> bool:
        used = {xy for ship in self.ships for xy in ship.coordinates}
        return all(self.in_bounds(xy) and xy not in used for xy in coords)

    def can_place(self, size: int, start: Coordinate, horizontal: bool) -> bool:
        return self._free(self._coords_for(start, size, horizontal))

    def place_ship(self, spec: ShipSpec, start: Coordinate, horizontal: bool) -> bool:
        coords = self._coords_for(start, spec.size, horizontal)
        if not self._free(coords):
            return False
        self.ships.append(Ship(spec, coords))
        return True

    def auto_place(self, specs: Iterable[ShipSpec]) -> None:
        for spec in specs:
            for _ in range(500):
                horizontal = bool(self.rng.getrandbits(1))
                if horizontal:
                    r = self.rng.randrange(self.size)
                    c = self.rng.randrange(self.size - spec.size + 1)
                else:
                    r = self.rng.randrange(self.size - spec.size + 1)
                    c = self.rng.randrange(self.size)
                if self.place_ship(spec, (r, c), horizontal):
                    break
            else:
                raise RuntimeError(f"Impossible de placer {spec.name}")

    def shoot(self, target: Coordinate) -> ShotResult:
        if not self.in_bounds(target):
            return ShotResult.INVALID
        if target in self.shots:
            return ShotResult.REPEAT
        for ship in self.ships:
            if target in ship.coordinates:
                self.shots[target] = True
                if ship.is_sunk(self.hits):
                    if all(xy in self.shots for xy in ship.coordinates):
                        return ShotResult.SUNK
                return ShotResult.HIT
        self.shots[target] = False
        return ShotResult.MISS

    @property
    def hits(self) -> List[Coordinate]:
        return [xy for xy, hit in self.shots.items() if hit]

    def all_sunk(self) -> bool:
        return all(ship.is_sunk(self.hits) for ship in self.ships)

    def render_public(self) -> str:
        grid = [['.' for _ in range(self.size)] for _ in range(self.size)]
        for (r, c), hit in self.shots.items():
            grid[r][c] = 'X' if hit else 'o'
        return '\n'.join(' '.join(row) for row in grid)

    def render_private(self) -> str:
        grid = [['.' for _ in range(self.size)] for _ in range(self.size)]
        for ship in self.ships:
            for (r, c) in ship.coordinates:
                grid[r][c] = '#'
        for (r, c), hit in self.shots.items():
            grid[r][c] = 'X' if hit else 'o'
        return '\n'.join(' '.join(row) for row in grid)
