"""World model and reservation guards for the Resistance Citadel generator."""
from dataclasses import dataclass
from typing import Dict, FrozenSet, Tuple

import config

Pos = Tuple[int, int, int]
Box = Tuple[int, int]


@dataclass(frozen=True)
class Reservation:
    name: str
    x: Box
    y: Box
    z: Box
    allowed_categories: FrozenSet[str]

    def contains(self, x: int, y: int, z: int) -> bool:
        return (
            self.x[0] <= x <= self.x[1]
            and self.y[0] <= y <= self.y[1]
            and self.z[0] <= z <= self.z[1]
        )


class World:
    """Sparse 64x64x160 block world."""

    def __init__(self):
        self.blocks: Dict[Pos, str] = {}
        self.reservations = []
        self.substitutions = []
        self.counts = {}
        self.stats = {}

    def reserve(self, name: str, x: Box, y: Box, z: Box, allowed_categories=()) -> Reservation:
        reservation = Reservation(name, tuple(x), tuple(y), tuple(z), frozenset(allowed_categories))
        if reservation.x[0] < 0 or reservation.z[0] < 0 or reservation.y[0] < 0:
            raise ValueError(f"Reservation {name} starts outside the structure")
        if reservation.x[1] >= config.SIZE_X or reservation.z[1] >= config.SIZE_Z:
            raise ValueError(f"Reservation {name} exceeds X/Z bounds")
        if reservation.y[1] >= config.SIZE_Y:
            raise ValueError(f"Reservation {name} exceeds Y bounds")
        self.reservations.append(reservation)
        return reservation

    def check_reserved(self, x: int, y: int, z: int, category: str = "structure") -> bool:
        """Only category-allowed writes may enter a reserved volume."""
        for reservation in self.reservations:
            if reservation.contains(x, y, z) and category not in reservation.allowed_categories:
                return False
        return True

    def set(self, x: int, y: int, z: int, block: str, category: str = "structure", replace: bool = True) -> bool:
        if not (0 <= x < config.SIZE_X and 0 <= y < config.SIZE_Y and 0 <= z < config.SIZE_Z):
            return False
        if not self.check_reserved(x, y, z, category):
            return False
        key = (x, y, z)
        if replace or key not in self.blocks:
            if block == "minecraft:air":
                self.blocks.pop(key, None)
                return True
            self.blocks[key] = block
        return True

    def fill(self, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int,
             block: str, category: str = "structure", hollow: bool = False) -> int:
        accepted = 0
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    if hollow and x not in (x1, x2) and y not in (y1, y2) and z not in (z1, z2):
                        continue
                    if self.set(x, y, z, block, category):
                        accepted += 1
        return accepted

    def count(self, label: str, amount: int = 1):
        self.counts[label] = self.counts.get(label, 0) + amount


def reserve_great_spaces(world: World):
    """Reserve voids before any construction pass writes blocks."""
    world.reserve(
        "field_of_valor",
        config.FIELD_BOX["x"],
        (config.GROUND_Y, config.SIZE_Y - 1),
        config.FIELD_BOX["z"],
        {"field_floor", "field_logo", "field_light", "field_edge", "field_stands", "field_allow"},
    )
    world.reserve(
        "cathedral_nave",
        config.NAVE_BOX["x"],
        config.NAVE_BOX["y"],
        config.NAVE_BOX["z"],
        {"nave_floor", "nave_furniture", "nave_piers", "nave_lighting", "nave_altar"},
    )
    world.reserve(
        "undercroft_great_hall",
        config.UNDERCROFT_BOX["x"],
        config.UNDERCROFT_BOX["y"],
        config.UNDERCROFT_BOX["z"],
        {"under_floor", "under_columns", "under_tables", "under_lighting", "under_totems"},
    )
