"""Bounded sparse block world with mandatory reserved-space write checks."""
from dataclasses import dataclass
from typing import Dict, Iterable, Optional, Tuple

import config

Pos = Tuple[int, int, int]  # x, y, z


@dataclass(frozen=True)
class Reservation:
    name: str
    x: Tuple[int, int]
    y: Tuple[int, int]
    z: Tuple[int, int]
    allowed: frozenset

    def contains(self, x, y, z):
        return self.x[0] <= x <= self.x[1] and self.y[0] <= y <= self.y[1] and self.z[0] <= z <= self.z[1]


class World:
    def __init__(self):
        self.blocks: Dict[Pos, str] = {}
        self.reservations = []
        self.substitutions = []
        self.counts = {}
        self.stats = {}

    def reserve(self, name, x, y, z, allowed=()):
        """Register a protected volume before any builders run."""
        r = Reservation(name, tuple(x), tuple(y), tuple(z), frozenset(allowed))
        if r.x[0] < 0 or r.z[0] < 0 or r.y[0] < 0 or r.x[1] >= config.SIZE_X or r.z[1] >= config.SIZE_Z or r.y[1] >= config.SIZE_Y:
            raise ValueError(f"Reservation {name} extends outside the structure")
        self.reservations.append(r)
        return r

    def check_reserved(self, x, y, z, category="structure"):
        """Return False when a write would violate any protected volume."""
        return all(not r.contains(x, y, z) or category in r.allowed for r in self.reservations)

    def set(self, x, y, z, block, category="structure", replace=True):
        if not (0 <= x < config.SIZE_X and 0 <= y < config.SIZE_Y and 0 <= z < config.SIZE_Z):
            return False
        if not self.check_reserved(x, y, z, category):
            return False
        key = (x, y, z)
        if replace or key not in self.blocks:
            self.blocks[key] = block
        return True

    def fill(self, x1, y1, z1, x2, y2, z2, block, category="structure", hollow=False):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    if hollow and x not in (x1, x2) and y not in (y1, y2) and z not in (z1, z2):
                        continue
                    self.set(x, y, z, block, category)

    def count(self, label, amount=1):
        self.counts[label] = self.counts.get(label, 0) + amount


def reserve_great_spaces(world):
    """Define voids first. Only named floor/detail categories may enter them."""
    world.reserve("field_of_valor", *[config.FIELD_BOX[axis] for axis in ("x",)],
                  config.FIELD_Y_RANGE, config.FIELD_BOX["z"],
                  {"field_floor", "field_logo", "field_light", "field_edge", "field_stands", "field_allow"})
    world.reserve("cathedral_nave", config.NAVE_BOX["x"], config.NAVE_BOX["y"], config.NAVE_BOX["z"],
                  {"nave_floor", "nave_furniture", "nave_piers", "nave_lighting", "nave_altar"})
    world.reserve("undercroft_great_hall", config.UNDERCROFT_BOX["x"], config.UNDERCROFT_BOX["y"], config.UNDERCROFT_BOX["z"],
                  {"under_floor", "under_columns", "under_tables", "under_lighting", "under_totems"})
    return world.reservations
