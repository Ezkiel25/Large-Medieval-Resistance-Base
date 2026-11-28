"""Field and fortification expansion helpers for the Resistance Citadel."""

import random
import config


EDGE = "field_edge"


def field_banner(world, x: int, z: int, height: int = 10):
    """Place a red/black heraldic banner on an oak pole."""
    y0 = config.GROUND_Y + 1
    for y in range(y0, y0 + height):
        world.set(x, y, z, "minecraft:oak_fence", EDGE)
    for y in range(y0 + 2, y0 + height - 1):
        world.set(x + 1, y, z, "minecraft:red_wool" if y % 2 else "minecraft:black_wool", EDGE)


def field_muster_yard(world, north: bool = True):
    """Add banners, tents, racks and hay seating to a muster yard."""
    z = 29 if north else 47
    for x in range(20, 44, 4):
        field_banner(world, x, z, 8)

    tent_z = z + (-1 if north else 1)
    for x in range(22, 42, 6):
        world.fill(x, config.GROUND_Y + 1, tent_z,
                   x + 2, config.GROUND_Y + 1, tent_z + 1,
                   "minecraft:red_carpet", EDGE)
        world.set(x, config.GROUND_Y + 2, tent_z, "minecraft:oak_fence", EDGE)
        world.set(x + 2, config.GROUND_Y + 2, tent_z, "minecraft:oak_fence", EDGE)
        world.set(x + 1, config.GROUND_Y + 3, tent_z, "minecraft:oak_fence", EDGE)

    for x in (24, 39):
        world.set(x, config.GROUND_Y + 1, z, "minecraft:hay_block", EDGE)
        world.set(x + 1, config.GROUND_Y + 1, z, "minecraft:barrel", EDGE)


def field_well(world):
    """Southwestern decorative well, kept out of the center lane."""
    x0, z0 = 20, 45
    for x in range(x0 - 1, x0 + 2):
        for z in range(z0 - 1, z0 + 2):
            if x in (x0 - 1, x0 + 1) or z in (z0 - 1, z0 + 1):
                world.set(x, config.GROUND_Y + 1, z, "minecraft:cobblestone", EDGE)
    world.set(x0, config.GROUND_Y + 1, z0, "minecraft:water", EDGE)
    world.set(x0, config.GROUND_Y + 3, z0 - 1, "minecraft:oak_fence", EDGE)
    world.set(x0, config.GROUND_Y + 3, z0 + 1, "minecraft:oak_fence", EDGE)
    world.set(x0, config.GROUND_Y + 4, z0 - 1, "minecraft:oak_fence", EDGE)
    world.set(x0, config.GROUND_Y + 4, z0 + 1, "minecraft:oak_fence", EDGE)


def field_trench_lines(world):
    """East flank slab trenches and spike gaps."""
    for z in range(31, 47, 3):
        world.fill(43, config.GROUND_Y + 1, z,
                   44, config.GROUND_Y + 1, z + 1,
                   "minecraft:stone_brick_slab", EDGE)
        world.set(45, config.GROUND_Y + 2, z, "minecraft:iron_bars", EDGE)
        world.set(45, config.GROUND_Y + 2, z + 1, "minecraft:oak_fence", EDGE)


def field_west_cover(world):
    """Shield wall, hay stacks and a low stone breach line."""
    for z in range(31, 47, 2):
        world.set(19, config.GROUND_Y + 1, z, "minecraft:hay_block", EDGE)
        world.set(20, config.GROUND_Y + 1, z, "minecraft:red_wool", EDGE)
        world.set(19, config.GROUND_Y + 2, z, "minecraft:black_wool", EDGE)
    for x in range(18, 23):
        world.set(x, config.GROUND_Y + 1, 43, "minecraft:cobblestone", EDGE)


def field_siege_park(world):
    """SE siege prop: ladder tower and simple catapult frame."""
    for z in range(44, 48):
        world.set(41, config.GROUND_Y + 1, z, "minecraft:spruce_log", EDGE)
        world.set(42, config.GROUND_Y + 1, z, "minecraft:spruce_log", EDGE)
    for y in range(config.GROUND_Y + 1, config.GROUND_Y + 5):
        world.set(41, y, 45, "minecraft:oak_fence", EDGE)
        world.set(42, y, 45, "minecraft:oak_fence", EDGE)
    world.set(41, config.GROUND_Y + 5, 45, "minecraft:spruce_slab", EDGE)


def build_field_details(world):
    field_muster_yard(world, north=True)
    field_muster_yard(world, north=False)
    field_well(world)
    field_trench_lines(world)
    field_west_cover(world)
    field_siege_park(world)

    # Standing edge braziers and a 20-banner minimum on the field boundary.
    banners = 0
    for z in (29, 48):
        for x in range(18, 46, 3):
            if banners >= 20:
                break
            field_banner(world, x, z, 8)
            banners += 1

    world.count("field_banners", banners)
    world.stats["field_banner_count"] = banners


def sealed_moat(world):
    """Six-block sealed moat ring around inset 1-3."""
    for x in range(config.SIZE_X):
        for z in range(config.SIZE_Z):
            inset = min(x, z, config.SIZE_X - 1 - x, config.SIZE_Z - 1 - z)
            if inset <= 3:
                for y in range(config.GROUND_Y - config.MOAT_DEPTH, config.GROUND_Y):
                    world.set(x, y, z, "minecraft:stone_bricks")
                if inset in (1, 2, 3):
                    world.set(x, config.GROUND_Y - config.MOAT_DEPTH + 1,
                              z, "minecraft:sea_lantern")


def curtain_wall(world):
    """Three-thick blast core and facades, wall walk, corbels and crenellations."""
    rng = random.Random(config.SEED)
    for x in range(config.SIZE_X):
        for z in range(config.SIZE_Z):
            inset = min(x, z, config.SIZE_X - 1 - x, config.SIZE_Z - 1 - z)
            if 4 <= inset <= 8:
                top = config.GROUND_Y + 29
                for y in range(config.GROUND_Y, top + 1):
                    if inset in (5, 6, 7):
                        block = config.BLAST_CORE
                    elif inset == 4:
                        block = rng.choice(config.STONE_VARIANTS[:3])
                    else:
                        block = rng.choice(config.STONE_VARIANTS)
                    world.set(x, y, z, block)

                if inset in (4, 8):
                    for y in (config.GROUND_Y + 6, config.GROUND_Y + 12,
                              config.GROUND_Y + 18, config.GROUND_Y + 24):
                        world.set(x, y, z, "minecraft:stone_brick_wall")

                if inset == 8:
                    world.set(x, top + 1, z, "minecraft:stone_brick_slab")
                    if (x + z) % 2 == 0:
                        world.set(x, top + 2, z, "minecraft:stone_bricks")


def gatehouse_airlock(world):
    """Hardened south gatehouse double-tower airlock and drawbridge."""
    y0 = config.GROUND_Y

    for tower_x in (24, 35):
        for x in range(tower_x, tower_x + 5):
            for z in range(51, 63):
                for y in range(y0, y0 + 56):
                    if x in (tower_x, tower_x + 4) or z in (51, 62):
                        world.set(x, y, z,
                                  config.BLAST_CORE if y > y0 + 12 else "minecraft:stone_bricks")
        for y in range(y0 + 48, y0 + 56):
            world.set(tower_x + 2, y, 56, "minecraft:red_stained_glass")

    # Portcullis and an interior passage through the gate.
    for z in range(51, 63):
        for y in range(y0 + 2, y0 + 12):
            world.set(29, y, z, "minecraft:iron_bars")
            world.set(35, y, z, "minecraft:iron_bars")
        world.set(32, y0 + 1, z, "minecraft:spruce_planks")

    for x in range(29, 36):
        world.set(x, y0 + 1, 51, "minecraft:iron_door")
        world.set(x, y0 + 10, 51, "minecraft:chain")

    # Drawbridge ramp from the moat lip into the southern passage.
    for i in range(10):
        z = 63 - i
        y = y0 - i // 3
        world.set(32, y, z, "minecraft:spruce_slab")

    world.count("gatehouse_towers", 2)
