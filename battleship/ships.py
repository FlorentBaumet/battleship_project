from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class ShipSpec:
    name: str
    size: int

FLEET: List[ShipSpec] = [
    ShipSpec("Carrier", 5),
    ShipSpec("Battleship", 4),
    ShipSpec("Cruiser", 3),
    ShipSpec("Submarine", 3),
    ShipSpec("Destroyer", 2),
]
