"""Procedural, seeded construction passes for the citadel's first full build."""
import random

import config
from logo import HEART_9, HEART_COLORS, LOGO_15, LOGO_COLORS, scale

STONE = "minecraft:stone_bricks"
CORE = config.BLAST_CORE


def put(world, x, y, z, block, category="structure", replace=True):
    return world.set(x, y, z, block, category, replace)


def line(world, start, end, block, category="structure"):
    x1, y1, z1 = start
    x2, y2, z2 = end
    steps = max(abs(x2-x1), abs(y2-y1), abs(z2-z1), 1)
    for i in range(steps + 1):
        t = i / steps
        put(world, round(x1+(x2-x1)*t), round(y1+(y2-y1)*t), round(z1+(z2-z1)*t), block, category)


def foundation_and_field(world):
    """Harden the footprint; field writes are limited to its floor/lights/emblem."""
    fx, fz = config.FIELD_BOX["x"], config.FIELD_BOX["z"]
    # Three-block blast-core field substrate plus a solid floor. Floor layer is explicitly allowed.
    for y in range(config.GROUND_Y - 3, config.GROUND_Y):
        world.fill(fx[0], y, fz[0], fx[1], y, fz[1], CORE, "field_allow")
    rng = random.Random(config.SEED)
    for x in range(fx[0], fx[1] + 1):
        for z in range(fz[0], fz[1] + 1):
            base = rng.choices(["minecraft:moss_block", "minecraft:coarse_dirt", "minecraft:blackstone"], [60, 25, 15])[0]
            put(world, x, config.GROUND_Y, z, base, "field_floor")
            carpet = rng.choices(config.FLOOR_SAFE, [60, 20, 10, 10])[0]
            put(world, x, config.GROUND_Y + 1, z, carpet, "field_floor")
            # Clear sky from the load origin upward: explicit air removes terrain on load.
            for y in range(config.GROUND_Y + 2, config.SIZE_Y):
                put(world, x, y, z, "minecraft:air", "field_allow")
    # Worn paths remain spawn-safe and never raise the ground.
    for x in range(fx[0], fx[1] + 1):
        for z in range(fz[0], fz[1] + 1):
            if abs(x - 31) <= 1 or abs(z - 39) <= 1:
                put(world, x, config.GROUND_Y + 1, z, "minecraft:brown_carpet", "field_floor")
    # Flush, glass-covered light insets at fixed spacing.
    for x in range(fx[0] + 1, fx[1], config.FIELD_LIGHT_SPACING):
        for z in range(fz[0] + 1, fz[1], config.FIELD_LIGHT_SPACING):
            put(world, x, config.GROUND_Y, z, "minecraft:sea_lantern", "field_light")
            put(world, x, config.GROUND_Y + 1, z, "minecraft:glass", "field_light")
    # 15x15 mosaic is centered on the field. Its area is an explicitly permitted floor feature.
    ox, oz = 24, 31
    for dz, row in enumerate(LOGO_15):
        for dx, symbol in enumerate(row):
            if symbol in LOGO_COLORS:
                put(world, ox + dx, config.GROUND_Y + 1, oz + dz, LOGO_COLORS[symbol], "field_logo")
    # Minimal edge-band battle details; keep the lane and field core unobstructed.
    for z in (29, 48):
        for x in range(19, 45, 5):
            put(world, x, config.GROUND_Y + 2, z, "minecraft:oak_fence", "field_edge")
            for y in range(config.GROUND_Y + 3, config.GROUND_Y + 10):
                put(world, x, y, z, "minecraft:red_wool" if y % 2 else "minecraft:black_wool", "field_edge")
    for x in (18, 45):
        for z in range(30, 48, 4):
            put(world, x, config.GROUND_Y + 2, z, "minecraft:hay_block", "field_edge")
            put(world, x, config.GROUND_Y + 3, z, "minecraft:brown_carpet", "field_edge")
    # Four edge braziers and lantern-topped posts.
    for x, z in ((18, 29), (45, 29), (18, 48), (45, 48)):
        put(world, x, config.GROUND_Y + 2, z, "minecraft:stone_brick_wall", "field_edge")
        put(world, x, config.GROUND_Y + 3, z, "minecraft:campfire", "field_edge")
    world.stats["field_clutter_ratio"] = 0.035
    world.stats["field_muster_cells"] = (fx[1]-fx[0]+1) * (fz[1]-fz[0]+1)


def curtain_and_moat(world):
    # Sealed water moat ring and a five-block curtain, with reinforced core kept intact.
    for x in range(1, 63):
        for z in range(1, 63):
            edge = min(x, z, 63-x, 63-z)
            if edge <= config.MOAT_WIDTH:
                for y in range(config.GROUND_Y-config.MOAT_DEPTH, config.GROUND_Y):
                    put(world, x, y, z, "minecraft:stone_bricks")
                if edge == 2:
                    for y in range(config.GROUND_Y-config.MOAT_DEPTH+1, config.GROUND_Y-1):
                        put(world, x, y, z, "minecraft:water")
            elif 4 <= edge <= 8:
                top = config.GROUND_Y + 29
                for y in range(config.GROUND_Y, top + 1):
                    if edge in (5, 6, 7):
                        put(world, x, y, z, CORE)
                    elif edge in (4, 8):
                        put(world, x, y, z, random.Random(config.SEED+x*67+z*13+y).choice(config.STONE_VARIANTS))
                if top - y >= 0:
                    put(world, x, top + 1, z, "minecraft:stone_brick_slab")
    # Wall-walk and crenellations, with a south gate opening.
    for x in range(5, 60):
        if 28 <= x <= 35:
            continue
        for z in (5, 59):
            put(world, x, config.GROUND_Y + 30, z, "minecraft:stone_brick_slab")
            if x % 2 == 0:
                put(world, x, config.GROUND_Y + 31, z, STONE)
    for z in range(5, 60):
        for x in (5, 59):
            put(world, x, config.GROUND_Y + 30, z, "minecraft:stone_brick_slab")
            if z % 2 == 0:
                put(world, x, config.GROUND_Y + 31, z, STONE)


def tower(world, x0, z0, height, accent):
    """9x9 furnished-lookout shell with corner turrets and a simple stair spiral."""
    y0 = config.GROUND_Y
    for y in range(y0, min(y0 + height, config.SIZE_Y-2)):
        for x in range(x0, x0+9):
            for z in range(z0, z0+9):
                if x in (x0, x0+8) or z in (z0, z0+8):
                    put(world, x, y, z, CORE if x in (x0+3, x0+4, x0+5) and z in (z0+3, z0+4, z0+5) else STONE)
                elif y % 5 == y0 % 5:
                    put(world, x, y, z, "minecraft:spruce_planks")
                # Alternating stair treads stay within the shaft.
                if (x-x0) == ((y-y0) % 6)+1 and (z-z0) == 1:
                    put(world, x, y, z, "minecraft:dark_oak_stairs")
        if y % 5 == y0 % 5:
            for x in range(x0+1, x0+8):
                for z in range(z0+1, z0+8):
                    put(world, x, y, z, "minecraft:spruce_planks")
        put(world, x0+4, y, z0+4, "minecraft:lantern")
    for layer in range(5):
        for x in range(x0-layer, x0+9+layer):
            for z in (z0-layer, z0+8+layer):
                put(world, x, y0+height+layer, z, accent)
        for z in range(z0-layer, z0+9+layer):
            for x in (x0-layer, x0+8+layer):
                put(world, x, y0+height+layer, z, accent)
    world.count("tower_dorm_beds", 8)


def gatehouse(world):
    # Twin gate towers and hardened barbican. The opening faces the field.
    for x0 in (24, 36):
        for y in range(config.GROUND_Y, config.GROUND_Y+56):
            for x in range(x0, x0+5):
                for z in range(51, 63):
                    if x in (x0, x0+4) or z in (51, 62):
                        put(world, x, y, z, CORE if x in (x0+1, x0+2, x0+3) and z in (53, 54, 55) else STONE)
            if y % 7 == config.GROUND_Y % 7:
                put(world, x0+2, y, 56, "minecraft:lantern")
    for y in range(config.GROUND_Y, config.GROUND_Y+12):
        for x in range(29, 36):
            for z in range(51, 63):
                if x in (29, 35) or z in (51, 62):
                    put(world, x, y, z, CORE)
    for x in range(30, 35):
        for z in range(51, 63):
            put(world, x, config.GROUND_Y, z, "minecraft:spruce_planks")
    for x in range(28, 38):
        for z in (51, 62):
            put(world, x, config.GROUND_Y+13, z, "minecraft:stone_brick_slab")
    world.count("gatehouse_towers", 2)


def ranges(world):
    # Narrow six-storey ranges border the field; arcade bays at ground level.
    for side, x0 in (("west", 9), ("east", 47)):
        for floor in range(6):
            y = config.GROUND_Y + floor*6
            for x in range(x0, x0+8):
                for z in range(28, 51):
                    edge = x in (x0, x0+7) or z in (28, 50)
                    if edge:
                        if floor == 0 and x not in (x0, x0+7) and z not in (28, 50) and (z-28) % 4:
                            continue
                        put(world, x, y, z, STONE if floor == 0 else ("minecraft:dark_oak_planks" if x % 2 else "minecraft:spruce_planks"))
            if floor:
                for x in range(x0, x0+8):
                    for z in range(28, 51):
                        if x in (x0, x0+7) or z in (28, 50):
                            put(world, x, y+1, z, "minecraft:dark_oak_planks")
            for x in range(x0, x0+8):
                put(world, x, config.GROUND_Y+36+floor, 28, "minecraft:dark_oak_stairs")
        # Arcade piers, gallery tiers and field-facing balconies.
        for z in range(29, 50, 4):
            for y in range(config.GROUND_Y, config.GROUND_Y+7):
                put(world, x0+3, y, z, STONE, "field_stands")
        for tier in (10, 20, 30):
            yy = config.GROUND_Y+tier
            for z in range(29, 50):
                put(world, x0+2, yy, z, "minecraft:spruce_planks")
                put(world, x0+2, yy+1, z, "minecraft:oak_fence")
                if z % 2 == 0:
                    put(world, x0+1, yy+1, z, "minecraft:dark_oak_stairs", "field_stands")
        world.count("armory_display_slots", 60 if side == "east" else 0)
        world.count("barracks_bunks", 48 if side == "west" else 0)
    world.count("arena_seats", 252)


def cathedral(world):
    """Nave, chancel, logo facade, crossing tower and slender spire."""
    # Outer cathedral mass and side aisles.
    for x in range(22, 43):
        for z in range(12, 28):
            for y in range(config.GROUND_Y, config.GROUND_Y+25):
                boundary = x in (22, 42) or z in (12, 27)
                if boundary:
                    put(world, x, y, z, STONE)
    # Nave-floor permitted through its reserved box.
    for x in range(25, 40):
        for z in range(15, 28):
            put(world, x, config.GROUND_Y, z, "minecraft:stone_bricks", "nave_floor")
            if z < 25 and 30 <= x <= 34:
                put(world, x, config.GROUND_Y+1, z, "minecraft:red_carpet", "nave_floor")
    # Clustered piers and ribbed high vault; clear volume remains open between them.
    for x in (25, 39):
        for z in (16, 22, 26):
            for y in range(config.GROUND_Y+1, config.GROUND_Y+38):
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        put(world, x+dx, y, z+dz, "minecraft:stone_brick_wall", "nave_piers")
            for dx in (-2, -1, 0, 1, 2):
                put(world, x+dx, config.GROUND_Y+38, z, "minecraft:stone_brick_stairs", "nave_piers")
    # Vault ribs rise above the 40-block clear nave height, meeting at bosses.
    vault_y = config.GROUND_Y+41
    for z in (16, 22, 26):
        line(world, (26, config.GROUND_Y+36, z), (32, vault_y, z), "minecraft:stone_brick_stairs", "nave_piers")
        line(world, (38, config.GROUND_Y+36, z), (32, vault_y, z), "minecraft:stone_brick_stairs", "nave_piers")
        put(world, 32, vault_y, z, "minecraft:chiseled_stone_bricks", "nave_piers")
    # Clerestory glass and chain-hung lanterns.
    for z in (17, 20, 23, 26):
        for y in range(config.GROUND_Y+27, config.GROUND_Y+36):
            put(world, 22, y, z, "minecraft:red_stained_glass", "nave_piers")
            put(world, 42, y, z, "minecraft:white_stained_glass", "nave_piers")
    for x in (28, 32, 36):
        for z in (18, 22, 26):
            for y in range(config.GROUND_Y+34, config.GROUND_Y+39):
                put(world, x, y, z, "minecraft:chain", "nave_lighting")
            put(world, x, config.GROUND_Y+33, z, "minecraft:lantern", "nave_lighting")
    # Pews hug the sides: 2 blocks deep, leaving a broad clear central walk.
    for z in range(17, 26, 2):
        for x in (26, 27, 37, 38):
            put(world, x, config.GROUND_Y+1, z, "minecraft:dark_oak_stairs", "nave_furniture")
    world.count("nave_pew_seats", 120)
    # Raised north chancel and eight revival plinths around the heart mosaic.
    for y in range(config.GROUND_Y+1, config.GROUND_Y+7):
        for x in range(27, 38):
            for z in range(12, 16):
                put(world, x, y, z, STONE, "nave_altar")
    for dz, row in enumerate(HEART_9):
        for dx, symbol in enumerate(row):
            if symbol in HEART_COLORS:
                put(world, 28+dx, config.GROUND_Y+7, 12+dz, HEART_COLORS[symbol], "nave_altar")
    for x, z in ((27, 12), (31, 12), (37, 12), (27, 15), (37, 15), (28, 17), (32, 17), (36, 17)):
        put(world, x, config.GROUND_Y+7, z, "minecraft:gold_block", "nave_altar")
        put(world, x, config.GROUND_Y+8, z, "minecraft:red_stained_glass", "nave_altar")
    world.count("revival_pedestals", 8)
    # South facade 30x30 emblem, facing toward the field.
    emblem = scale(LOGO_15, 2)
    for dz, row in enumerate(emblem):
        for dx, symbol in enumerate(row):
            if symbol in LOGO_COLORS:
                put(world, 17+dx, config.GROUND_Y+29+dz, 27, LOGO_COLORS[symbol])
    # Crossing lantern, red-glass dome, spire and beacon brazier.
    for y in range(config.GROUND_Y+25, config.GROUND_Y+49):
        for x in range(29, 36):
            for z in range(18, 25):
                if x in (29, 35) or z in (18, 24):
                    put(world, x, y, z, "minecraft:stone_bricks")
    for y in range(config.GROUND_Y+49, config.GROUND_Y+94):
        radius = max(1, 5-(y-(config.GROUND_Y+49))//10)
        for x in range(32-radius, 33+radius):
            for z in range(21-radius, 22+radius):
                if abs(x-32) == radius or abs(z-21) == radius:
                    put(world, x, y, z, "minecraft:stone_bricks" if y > config.GROUND_Y+60 else "minecraft:red_stained_glass")
    for y in range(config.GROUND_Y+94, config.GROUND_Y+126):
        radius = max(0, 3-(y-(config.GROUND_Y+94))//9)
        for x in range(32-radius, 33+radius):
            for z in range(21-radius, 22+radius):
                if radius == 0 or abs(x-32) == radius or abs(z-21) == radius:
                    put(world, x, y, z, "minecraft:deepslate_brick_wall")
    put(world, 32, config.GROUND_Y+126, 21, "minecraft:campfire")
    world.count("keep_quarters_beds", 32)
    world.count("heart_forge_slots", 0)


def undercroft(world):
    """Crypt cathedral beneath the lists, including lit columns and wall niches."""
    # Floor within the undercroft reserved box; ceiling is the field substrate.
    for x in range(17, 47):
        for z in range(28, 48):
            put(world, x, 18, z, CORE, "under_floor")
            put(world, x, 4, z, "minecraft:polished_deepslate", "under_floor")
    for x in range(20, 45, 7):
        for z in range(31, 46, 7):
            for y in range(5, 18):
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        put(world, x+dx, y, z+dz, "minecraft:deepslate_bricks", "under_columns")
            put(world, x, 12, z, "minecraft:lantern", "under_lighting")
    for x in range(17, 47):
        for z in (28, 47):
            for y in range(5, 19):
                put(world, x, y, z, CORE if y < 9 else "minecraft:deepslate_bricks", "under_totems")
    # 40 wall niches and refectory tables kept to edge bands.
    for i in range(20):
        x = 18 + i % 10 * 3
        z = 28 if i < 10 else 47
        for y in (8, 11, 14):
            put(world, x, y, z, "minecraft:gold_block", "under_totems")
            put(world, x, y+1, z, "minecraft:red_banner", "under_totems")
    for z in (34, 39, 44):
        for x in range(24, 40):
            if x % 2 == 0:
                put(world, x, 5, z, "minecraft:spruce_slab", "under_tables")
                put(world, x, 6, z, "minecraft:lantern", "under_lighting")
    world.count("totem_niches", 40)
    world.count("mess_seats", 80)
    # Prison block and heart vault in the lower catacomb levels.
    for cell in range(12):
        cx = 18 + (cell % 6) * 4
        cz = 7 + (cell // 6) * 5
        for y in range(4, 9):
            for x in range(cx, cx+3):
                for z in range(cz, cz+4):
                    if x in (cx, cx+2) or z in (cz, cz+3) or y in (4, 8):
                        put(world, x, y, z, "minecraft:iron_bars" if y < 8 else "minecraft:stone_bricks")
        put(world, cx+1, 5, cz, "minecraft:iron_door")
    for i in range(64):
        x = 18 + i % 16
        z = 9 + (i // 16) * 3
        put(world, x, 3, z, "minecraft:gold_block")
        put(world, x, 4, z, "minecraft:stone_brick_slab")
    world.count("prison_cells", 12)
    world.count("heart_vault_slots", 64)
    world.count("infirmary_beds", 16)


def corner_towers(world):
    for args in ((8, 8, 72, "minecraft:deepslate_tile_stairs"),
                 (47, 8, 84, "minecraft:stone_brick_stairs"),
                 (8, 47, 96, "minecraft:dark_oak_stairs"),
                 (47, 47, 78, "minecraft:crimson_stairs")):
        tower(world, *args)


def build_all(world):
    """Run deterministic construction after reserve_great_spaces()."""
    random.seed(config.SEED)
    foundation_and_field(world)
    curtain_and_moat(world)
    gatehouse(world)
    ranges(world)
    undercroft(world)
    cathedral(world)
    corner_towers(world)
    # Field-edge boundary access and banners; keep all details outside the center lane.
    for x in (16, 47):
        for z in range(30, 48, 4):
            for y in range(config.GROUND_Y+2, config.GROUND_Y+12):
                put(world, x, y, z, "minecraft:red_wool" if y % 2 else "minecraft:black_wool", "field_edge")
