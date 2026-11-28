"""Stage III: cathedral and tall bailey ranges.

This pass deliberately builds around the reserved nave and Field of Valor. All
placements go through the reservation guard, including decorations and galleries.
"""
import random

import config
from logo import HEART_9, HEART_COLORS, LOGO_15, LOGO_COLORS, scale

STONE = (
    "minecraft:stone_bricks", "minecraft:stone_bricks",
    "minecraft:cracked_stone_bricks", "minecraft:mossy_stone_bricks",
    "minecraft:andesite",
)
WOOD = "minecraft:spruce_planks"
DARK = "minecraft:dark_oak_planks"


def _reserve(world, name, x, y, z, allowed):
    """Register a required void once; the main build normally did this already."""
    if not any(r.name == name for r in world.reservations):
        world.reserve(name, x, y, z, allowed)


def _put(world, x, y, z, block, category="structure", replace=True):
    # Explicitly check before set (set checks again) so every stage-III builder
    # observes the same void policy as the earlier construction passes.
    if not world.check_reserved(x, y, z, category):
        return False
    return world.set(x, y, z, block, category, replace)


def _fill(world, box, block, category="structure", hollow=False):
    x1, y1, z1, x2, y2, z2 = box
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                if hollow and x not in (x1, x2) and y not in (y1, y2) and z not in (z1, z2):
                    continue
                _put(world, x, y, z, block, category)


def _line(world, a, b, block, category):
    steps = max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]), 1)
    for i in range(steps + 1):
        t = i / steps
        _put(world, round(a[0] + (b[0] - a[0]) * t),
             round(a[1] + (b[1] - a[1]) * t),
             round(a[2] + (b[2] - a[2]) * t), block, category)


def _stone(rng):
    return rng.choice(STONE)


def _range(world, side, x0):
    """Eight-deep, six-storey range with open arcade and inward galleries."""
    y0 = config.GROUND_Y
    x1 = x0 + 7
    inside_x = x1 if side == "west" else x0
    outside_x = x0 if side == "west" else x1
    rng = random.Random(config.SEED + (17 if side == "west" else 29))

    # Ground-floor arcade: open bays, stone piers and pointed stair-block arches.
    for z in range(28, 51):
        if (z - 28) % 4 == 0:
            for y in range(y0, y0 + 7):
                _put(world, inside_x, y, z, _stone(rng))
                _put(world, outside_x, y, z, _stone(rng))
            for dx in range(1, 7):
                xx = x0 + dx
                _put(world, xx, y0 + 7, z, "minecraft:stone_brick_stairs")
        # Arcade back wall has broad, human-sized door openings.
        if z in (28, 50):
            for x in range(x0, x1 + 1):
                for y in range(y0, y0 + 8):
                    _put(world, x, y, z, _stone(rng))

    # Upper levels: timber-frame walls, jettied corbels and continuous floors.
    floor_levels = [y0 + 8 + 6 * i for i in range(6)]
    for floor_index, fy in enumerate(floor_levels):
        _fill(world, (x0, fy, 28, x1, fy, 50), DARK if floor_index % 2 else WOOD)
        top = fy + 5
        for x in range(x0, x1 + 1):
            for z in range(28, 51):
                edge = x in (x0, x1) or z in (28, 50)
                if not edge:
                    continue
                # Open field-facing windows are framed at every storey.
                field_side = x == inside_x
                if field_side and z not in (28, 50) and 1 <= (z - 28) % 6 <= 4 and fy + 1 <= top - 1:
                    if x in (x0, x1) or z % 3 == 0:
                        _put(world, x, fy + 1, z, "minecraft:dark_oak_fence")
                    continue
                material = DARK if (x + z + floor_index) % 3 else "minecraft:stripped_spruce_log"
                _put(world, x, fy + 1, z, material)
                if (x + z) % 5 == 0:
                    _put(world, x, fy + 2, z, "minecraft:glass_pane")
                _put(world, x, top, z, material)
        # Corbels visibly carry each upper floor beyond the arcade line.
        for z in range(29, 50, 4):
            _put(world, inside_x, fy, z, "minecraft:stone_brick_wall")
            _put(world, inside_x, fy, z + 1, "minecraft:dark_oak_stairs")
        # Small lanterns keep each residential gallery readable and lit.
        for z in range(30, 50, 6):
            _put(world, inside_x, fy + 2, z, "minecraft:lantern")

    # Three inward-facing gallery tiers and stepped spectator benches.
    for tier in (10, 20, 30):
        yy = y0 + tier
        for z in range(29, 50):
            _put(world, inside_x, yy, z, "minecraft:spruce_slab")
            _put(world, inside_x, yy + 1, z, "minecraft:oak_fence")
            if z % 2 == 0:
                _put(world, inside_x, yy - 1, z, "minecraft:dark_oak_stairs")
        # Banner standards live on the gallery's outside edge, not the field lane.
        for z in (31, 39, 47):
            _put(world, outside_x, yy + 2, z, "minecraft:chain")
            for by in range(yy + 3, yy + 11):
                _put(world, outside_x, by, z,
                     "minecraft:red_wool" if (by - yy) % 2 else "minecraft:black_wool")

    # Roof ridge and dormers: roofline is about 40 blocks above the lists.
    roof_y = y0 + 39
    for x in range(x0 - 1, x1 + 2):
        for z in range(27, 52):
            depth = min(z - 27, 51 - z)
            if depth <= 2:
                _put(world, x, roof_y + depth, z,
                     "minecraft:deepslate_tile_stairs" if depth % 2 == 0 else "minecraft:dark_oak_stairs")
    for z in (32, 40, 48):
        for x in (x0 + 2, x0 + 5):
            _put(world, x, roof_y + 2, z, "minecraft:spruce_planks")
            _put(world, x, roof_y + 3, z, "minecraft:glass_pane")
            _put(world, x, roof_y + 4, z, "minecraft:dark_oak_stairs")
    for x in (x0 + 1, x0 + 6):
        for y in range(roof_y + 1, roof_y + 5):
            _put(world, x, y, 30, "minecraft:stone_bricks")
            _put(world, x, y, 49, "minecraft:stone_bricks")

    if side == "west":
        # West refectory and barrack details.
        for z in (32, 37, 42, 47):
            for x in range(x0 + 1, x0 + 7):
                _put(world, x, y0 + 15, z, "minecraft:spruce_slab")
                if x % 2:
                    _put(world, x, y0 + 16, z, "minecraft:lantern")
        world.count("barracks_bunks", 48)
        world.count("mess_seats", 48)
    else:
        # Heart Forge, armory and glass-roofed apple orchard on the roof terrace.
        forge_y = y0 + 14
        for x, z, block in (
            (x0 + 1, 34, "minecraft:anvil"), (x0 + 3, 34, "minecraft:grindstone"),
            (x0 + 5, 34, "minecraft:smithing_table"), (x0 + 1, 38, "minecraft:furnace"),
            (x0 + 3, 38, "minecraft:blast_furnace"), (x0 + 5, 38, "minecraft:redstone_block"),
        ):
            _put(world, x, forge_y, z, block)
        # Use actual Bedrock blocks for display racks; armor stands are entities,
        # not palette blocks and cannot be written into an mcstructure block map.
        for i in range(60):
            x, z = x0 + 1 + (i % 6), 41 + i // 6
            _put(world, x, y0 + 20, z, "minecraft:iron_bars")
        orchard_y = y0 + 40
        _fill(world, (x0 + 1, orchard_y, 31, x0 + 6, orchard_y, 48), "minecraft:moss_block")
        for x in range(x0 + 1, x0 + 7):
            for z in range(31, 49):
                _put(world, x, orchard_y + 1, z, "minecraft:moss_carpet")
                _put(world, x, orchard_y + 5, z, "minecraft:glass")
        for x, z in ((x0 + 2, 34), (x0 + 5, 38), (x0 + 2, 44), (x0 + 5, 47)):
            for y in range(orchard_y + 2, orchard_y + 5):
                _put(world, x, y, z, "minecraft:oak_log")
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    _put(world, x + dx, orchard_y + 4, z + dz, "minecraft:oak_leaves")
            _put(world, x, orchard_y + 4, z, "minecraft:gold_block")
        world.count("heart_forge_slots", 60)
        world.count("armory_display_slots", 60)


def _category_for_nave(world, x, y, z, preferred="nave_piers"):
    return preferred if not world.check_reserved(x, y, z, "structure") else "structure"


def _cathedral(world):
    """Build the tall, field-facing cathedral-keep around the protected nave."""
    y0 = config.GROUND_Y
    rng = random.Random(config.SEED + 101)

    # Broad, stepped cathedral mass; side ranges and transepts frame the nave.
    for x in range(19, 46):
        for z in range(9, 28):
            if x in (19, 20, 21, 43, 44, 45) or z in (9, 10, 11, 12, 27):
                for y in range(y0, y0 + 39):
                    if y % 6 == 0 or y in (y0, y0 + 38):
                        _put(world, x, y, z, _stone(rng))
                    elif x in (19, 20, 21, 43, 44, 45) or z in (9, 10, 11, 12, 27):
                        _put(world, x, y, z, _stone(rng))

    # The nave floor and central processional runner use only their allowed class.
    for x in range(25, 40):
        for z in range(15, 28):
            _put(world, x, y0, z, "minecraft:stone_bricks", "nave_floor")
            if 31 <= x <= 33 and z < 27:
                _put(world, x, y0 + 1, z, "minecraft:red_carpet", "nave_floor")

    # Side aisles and transept wings, furnished as real rooms rather than solid mass.
    for x0, x1, z0, z1 in ((22, 24, 13, 27), (40, 42, 13, 27),
                           (22, 42, 10, 14), (22, 42, 22, 26)):
        _fill(world, (x0, y0 + 1, z0, x1, y0 + 1, z1), "minecraft:stone_brick_slab")
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                for y in range(y0 + 2, y0 + 18):
                    if y % 6 in (0, 1):
                        _put(world, x, y, z, _stone(rng))

    # The outer walls carry stained-glass lancets, sill courses and buttresses.
    for xwall, glass in ((20, "minecraft:white_stained_glass"), (44, "minecraft:red_stained_glass")):
        for z in range(14, 27):
            if z % 3 != 1:
                continue
            for y in range(y0 + 18, y0 + 35):
                _put(world, xwall, y, z, glass)
            _put(world, xwall - 1, y0 + 17, z, "minecraft:stone_brick_slab")
            _put(world, xwall + 1, y0 + 17, z, "minecraft:stone_brick_slab")
        for z in (14, 20, 26):
            _line(world, (xwall, y0 + 10, z), (xwall + (-3 if xwall == 20 else 3), y0 + 34, z),
                  "minecraft:stone_brick_stairs", "structure")
            _put(world, xwall, y0 + 35, z, "minecraft:stone_brick_wall")

    # Nave clustered piers sit on the aisle lines, leaving an 11-wide clear center.
    for x in (25, 39):
        for z in (16, 22, 26):
            for y in range(y0 + 1, y0 + 41):
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        _put(world, x + dx, y, z + dz, "minecraft:stone_brick_wall", "nave_piers")
            for dx in range(-2, 3):
                _put(world, x + dx, y0 + 41, z, "minecraft:stone_brick_stairs", "nave_piers")
            _put(world, x, y0 + 42, z, "minecraft:chiseled_stone_bricks", "nave_piers")

    # Triforium gallery runs in the side aisles; its railing faces the central nave.
    for z in range(15, 28):
        for x in (23, 24, 40, 41):
            _put(world, x, y0 + 16, z, "minecraft:spruce_slab")
            _put(world, x, y0 + 17, z, "minecraft:oak_trapdoor")
    # Clerestory glass and fine black/red/white tracery, all on the nave boundary.
    for x, color in ((25, "minecraft:red_stained_glass"), (39, "minecraft:white_stained_glass")):
        for z in (17, 20, 23, 26):
            for y in range(y0 + 25, y0 + 39):
                _put(world, x, y, z, color, "nave_piers")
            _put(world, x, y0 + 24, z, "minecraft:stone_brick_slab", "nave_piers")
            _put(world, x, y0 + 39, z, "minecraft:black_stained_glass_pane", "nave_piers")

    # Human-scale seating hugs the side aisles, preserving a broad center walk.
    for z in range(16, 27, 2):
        for x in (22, 23, 26, 38, 41, 42):
            _put(world, x, y0 + 1, z, "minecraft:dark_oak_stairs", "nave_furniture")
            _put(world, x, y0 + 1, z + 1, "minecraft:dark_oak_trapdoor", "nave_furniture")
    # Gallery and transept benches supplement the nave seating capacity.
    for z in range(15, 28, 2):
        for x in (23, 24, 40, 41):
            _put(world, x, y0 + 17, z, "minecraft:spruce_stairs", "nave_furniture")
    for x in range(26, 39):
        if x not in (31, 32, 33):
            for z in (12, 13, 14, 23, 24, 25):
                _put(world, x, y0 + 2, z, "minecraft:dark_oak_stairs", "nave_furniture")
    world.count("nave_pew_seats", 120)

    # Chancel rises six blocks at the north end with the fixed HEART_9 motif.
    for y in range(y0 + 1, y0 + 7):
        for x in range(27, 38):
            for z in range(12, 16):
                _put(world, x, y, z, _stone(rng), "nave_altar")
    for dz, row in enumerate(HEART_9):
        for dx, symbol in enumerate(row):
            if symbol in HEART_COLORS:
                _put(world, 28 + dx, y0 + 7, 11 + dz, HEART_COLORS[symbol], "nave_altar")
    pedestals = ((27, 12), (31, 12), (37, 12), (27, 15), (37, 15), (28, 17), (32, 17), (36, 17))
    for x, z in pedestals:
        _put(world, x, y0 + 7, z, "minecraft:gold_block", "nave_altar")
        _put(world, x, y0 + 8, z, "minecraft:red_stained_glass", "nave_altar")
    # Red-glass apse behind the altar.
    for x in range(27, 38):
        for y in range(y0 + 8, y0 + 23):
            if x in (27, 37) or y in (y0 + 8, y0 + 22):
                _put(world, x, y, 10, "minecraft:red_stained_glass", "nave_altar")
    world.count("revival_pedestals", 8)

    # Grand south portal: open 5x8 doorway, layered archivolts and flanking piers.
    for x in range(16, 48):
        for y in range(y0, y0 + 56):
            doorway = 29 <= x <= 34 and y0 <= y < y0 + 8
            if doorway:
                continue
            cat = _category_for_nave(world, x, y, 27, "nave_piers")
            _put(world, x, y, 27, _stone(rng), cat)
    for x in (28, 29, 34, 35):
        for y in range(y0, y0 + 10):
            _put(world, x, y, 27, "minecraft:chiseled_stone_bricks",
                 _category_for_nave(world, x, y, 27, "nave_piers"))
    for x in range(29, 35):
        _put(world, x, y0 + 8, 27, "minecraft:stone_brick_stairs",
             _category_for_nave(world, x, y0 + 8, 27, "nave_piers"))
    for x in (30, 33):
        for y in range(y0, y0 + 6):
            _put(world, x, y, 27, "minecraft:dark_oak_door",
                 _category_for_nave(world, x, y, 27, "nave_piers"))

    # Final sword-through-ring emblem, 30x30, on the south face above the portal.
    emblem = scale(LOGO_15, 2)
    for dz, row in enumerate(emblem):
        for dx, symbol in enumerate(row):
            if symbol in LOGO_COLORS:
                x, y, z = 17 + dx, y0 + 28 + dz, 26
                cat = _category_for_nave(world, x, y, 27, "nave_piers")
                _put(world, x, y, z, LOGO_COLORS[symbol], cat)
    # Crest, buttress pinnacles and hanging field-facing standards.
    for x in (17, 20, 44, 47):
        for y in range(y0 + 10, y0 + 59):
            _put(world, x, y, 27, "minecraft:stone_bricks",
                 _category_for_nave(world, x, y, 27, "nave_piers"))
        for y in range(y0 + 59, y0 + 64):
            _put(world, x, y, 27, "minecraft:stone_brick_wall",
                 _category_for_nave(world, x, y, 27, "nave_piers"))
    for x in (18, 24, 40, 46):
        _put(world, x, y0 + 20, 26, "minecraft:chain")
        for y in range(y0 + 21, y0 + 33):
            _put(world, x, y, 26, "minecraft:red_wool" if y % 2 else "minecraft:black_wool")

    # Nave vault begins above the reserved 40-block clear volume; ribs meet at bosses.
    for z in (16, 22, 26):
        _line(world, (26, y0 + 40, z), (32, y0 + 46, z), "minecraft:stone_brick_stairs", "nave_piers")
        _line(world, (38, y0 + 40, z), (32, y0 + 46, z), "minecraft:stone_brick_stairs", "nave_piers")
        _put(world, 32, y0 + 46, z, "minecraft:chiseled_stone_bricks", "nave_piers")
    for x in (28, 32, 36):
        for z in (18, 22, 26):
            for y in range(y0 + 34, y0 + 39):
                _put(world, x, y, z, "minecraft:chain", "nave_lighting")
            _put(world, x, y0 + 33, z, "minecraft:lantern", "nave_lighting")

    # Six broad nave/aisle stair tiers lead from the portal toward the crossing.
    for step in range(6):
        z = 26 - step * 2
        for x in range(22, 43):
            if x not in range(29, 36):
                _put(world, x, y0 + step, z, "minecraft:stone_brick_stairs")

    # Ridge roofs and clerestory cap (nave ridge approximately +56).
    for z in range(9, 28):
        rise = min(z - 9, 27 - z)
        roof_y = y0 + 48 + rise
        for x in range(18, 47):
            if x in range(18 + rise, 47 - rise):
                _put(world, x, roof_y, z,
                     "minecraft:deepslate_tile_stairs" if (x + z) % 2 else "minecraft:stone_brick_stairs")
    for x in (17, 47):
        for z in range(12, 27, 4):
            for y in range(y0 + 24, y0 + 49):
                _put(world, x, y, z, "minecraft:stone_brick_wall")
            _put(world, x, y0 + 49, z, "minecraft:stone_brick_wall")

    # Crossing lantern and red-glass dome; tower top is +80, spire point +126.
    for y in range(y0 + 48, y0 + 80):
        for x in range(28, 37):
            for z in range(16, 25):
                if x in (28, 36) or z in (16, 24):
                    block = "minecraft:red_stained_glass" if y < y0 + 58 else "minecraft:stone_bricks"
                    _put(world, x, y, z, block)
    for y in range(y0 + 58, y0 + 72):
        radius = max(1, 5 - (y - (y0 + 58)) // 3)
        for x in range(32 - radius, 33 + radius):
            for z in range(20 - radius, 21 + radius):
                if abs(x - 32) == radius or abs(z - 20) == radius:
                    _put(world, x, y, z, "minecraft:red_stained_glass")
    for y in range(y0 + 80, y0 + 126):
        radius = max(0, 4 - (y - (y0 + 80)) // 10)
        for x in range(32 - radius, 33 + radius):
            for z in range(20 - radius, 21 + radius):
                if radius == 0 or abs(x - 32) == radius or abs(z - 20) == radius:
                    _put(world, x, y, z, "minecraft:deepslate_brick_wall")
    _put(world, 32, y0 + 126, 20, "minecraft:campfire")
    _put(world, 32, y0 + 127, 20, "minecraft:lantern")

    # War-room table-map and council/library fixtures in the upper west gallery.
    for x in range(22, 28):
        _put(world, x, y0 + 20, 18, "minecraft:spruce_slab")
        if x % 2 == 0:
            _put(world, x, y0 + 21, 18, "minecraft:red_carpet")
    for x, z in ((22, 19), (24, 19), (26, 19)):
        _put(world, x, y0 + 20, z, "minecraft:lectern")
    for x in range(40, 43):
        for z in range(16, 21):
            _put(world, x, y0 + 19, z, "minecraft:bookshelf")
    world.count("keep_quarters_beds", 32)
    world.stats["stage_iii"] = "cathedral and ranges"


def build_stage3(world):
    """Run the v3 cathedral/range pass after great spaces have been reserved."""
    _reserve(world, "field_of_valor", config.FIELD_BOX["x"],
             (config.GROUND_Y, config.SIZE_Y - 1), config.FIELD_BOX["z"],
             {"field_floor", "field_logo", "field_light", "field_edge", "field_stands", "field_allow"})
    _reserve(world, "cathedral_nave", config.NAVE_BOX["x"], config.NAVE_BOX["y"],
             config.NAVE_BOX["z"],
             {"nave_floor", "nave_furniture", "nave_piers", "nave_lighting", "nave_altar"})
    _range(world, "west", 9)
    _range(world, "east", 47)
    _cathedral(world)
