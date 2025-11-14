from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, List, Optional
import random

from .board import Board, ShotResult
from .ships import FLEET

Coordinate = Tuple[int, int]

@dataclass
class Game:
    size: int = 10
    seed: int | None = None
    auto_place_player: bool = True

    def __post_init__(self):
        self.rng = random.Random(self.seed)
        self.player = Board(self.size, self.rng)
        self.cpu = Board(self.size, self.rng)

        if self.auto_place_player:
            self.player.auto_place(FLEET)

        self.cpu.auto_place(FLEET)

        self.cpu_memory: set[Coordinate] = set()
        self.cpu_targets: List[Coordinate] = []
        self.cpu_hits_chain: List[Coordinate] = []
        self.cpu_line_dir: Optional[Tuple[int, int]] = None

    def _in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.size and 0 <= c < self.size

    def _enqueue_if_valid(self, coord: Coordinate):
        if not self._in_bounds(*coord):
            return
        if coord in self.cpu_memory or coord in self.cpu_targets:
            return
        self.cpu_targets.append(coord)

    def _neighbors_cross(self, r: int, c: int) -> List[Coordinate]:
        return [(r-1, c), (r+1, c), (r, c-1), (r, c+1)]

    def _extend_along_line(self) -> Optional[Coordinate]:
        if not self.cpu_hits_chain or not self.cpu_line_dir:
            return None
        dr, dc = self.cpu_line_dir
        chain = sorted(self.cpu_hits_chain, key=lambda xy: (xy[0]*dr + xy[1]*dc))
        head = (chain[0][0] - dr, chain[0][1] - dc)
        tail = (chain[-1][0] + dr, chain[-1][1] + dc)
        for cand in (head, tail):
            if self._in_bounds(*cand) and cand not in self.cpu_memory:
                return cand
        self.cpu_line_dir = None
        return None

    def _choose_cpu_shot(self) -> Coordinate:
        if self.cpu_line_dir and self.cpu_hits_chain:
            cand = self._extend_along_line()
            if cand is not None:
                self.cpu_memory.add(cand)
                return cand
        while self.cpu_targets:
            cand = self.cpu_targets.pop(0)
            if cand not in self.cpu_memory and self._in_bounds(*cand):
                self.cpu_memory.add(cand)
                return cand
        while True:
            r = self.rng.randrange(self.size)
            c = self.rng.randrange(self.size)
            if (r, c) not in self.cpu_memory:
                self.cpu_memory.add((r, c))
                return (r, c)

    def _update_after_cpu_shot(self, coord: Coordinate, result: ShotResult):
        r, c = coord
        if result in (ShotResult.HIT, ShotResult.SUNK):
            self.cpu_hits_chain.append(coord)
            if result == ShotResult.SUNK:
                self.cpu_targets.clear()
                self.cpu_hits_chain.clear()
                self.cpu_line_dir = None
                return
            for n in self._neighbors_cross(r, c):
                self._enqueue_if_valid(n)
            if len(self.cpu_hits_chain) >= 2 and self.cpu_line_dir is None:
                (r1, c1), (r2, c2) = self.cpu_hits_chain[-2], self.cpu_hits_chain[-1]
                dr = 0 if r1 == r2 else (1 if r2 > r1 else -1)
                dc = 0 if c1 == c2 else (1 if c2 > c1 else -1)
                if (dr, dc) != (0, 0):
                    self.cpu_line_dir = (dr, dc)
                    self.cpu_targets = [t for t in self.cpu_targets if t not in self.cpu_memory]

    def fire_player(self, r: int, c: int) -> ShotResult:
        return self.cpu.shoot((r, c))

    def fire_cpu(self) -> ShotResult:
        target = self._choose_cpu_shot()
        res = self.player.shoot(target)
        self._update_after_cpu_shot(target, res)
        return res

    def is_over(self) -> bool:
        return self.player.all_sunk() or self.cpu.all_sunk()
