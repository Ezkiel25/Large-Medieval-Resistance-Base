"""Export and validate a Bedrock Edition .mcstructure file."""
import argparse
import json
import random
from pathlib import Path

import nbtlib
from nbtlib import tag

import config
from builders import (
    corner_towers,
    curtain_and_moat,
    foundation_and_field,
    gatehouse,
    undercroft,
)
from stage3 import build_stage3
from world import World, reserve_great_spaces


def make_nbt(world: World, size=None):
    """
    Create the Bedrock .mcstructure compound expected by modern Bedrock versions.

    Bedrock stores block_indices as two IntArrays, one for the primary/second layers.
    The primary array contains palette indices in X fastest, Z next, Y slowest order:
    index = x + z * size_x + y * size_x * size_z.
    """
    sx, sy, sz = size or (config.SIZE_X, config.SIZE_Y, config.SIZE_Z)
    palette_names = ["minecraft:air"]
    palette_lookup = {"minecraft:air": 0}

    primary = [0] * (sx * sy * sz)
    secondary = [-1] * (sx * sy * sz)

    for (x, y, z), block in world.blocks.items():
        if not (0 <= x < sx and 0 <= y < sy and 0 <= z < sz):
            continue
        if block not in palette_lookup:
            palette_lookup[block] = len(palette_names)
            palette_names.append(block)
        primary[x + z * sx + y * sx * sz] = palette_lookup[block]

    palette = tag.List[tag.Compound]()
    for block_name in palette_names:
        palette.append(tag.Compound({
            "name": tag.String(block_name),
            "states": tag.Compound(),
            "version": tag.Int(config.BLOCK_VERSION),
        }))

    structure = tag.Compound({
        "format_version": tag.Int(1),
        "size": tag.List[tag.Int]([tag.Int(sx), tag.Int(sy), tag.Int(sz)]),
        "structure_world_origin": tag.List[tag.Int]([tag.Int(0), tag.Int(0), tag.Int(0)]),
        "structure": tag.Compound({
            "block_indices": tag.List[tag.List[tag.IntArray]]([
                tag.List[tag.IntArray]([tag.IntArray(primary)]),
                tag.List[tag.IntArray]([tag.IntArray(secondary)]),
            ]),
            "entities": tag.List[tag.Compound](),
            "palette": tag.Compound({
                "default": tag.Compound({
                    "block_palette": palette,
                    "block_position_data": tag.Compound(),
                })
            }),
        }),
    })
    return structure


def export_structure(world: World, path: str, size=None):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    root = make_nbt(world, size)
    nbtlib.File(root, gzipped=False, byteorder="little").save(path)


def _floor_clear(world: World, x1: int, x2: int, z1: int, z2: int,
                 y1: int, y2: int) -> list:
    issues = []
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(y1, y2 + 1):
                block = world.blocks.get((x, y, z))
                if block is not None:
                    issues.append((x, y, z, block))
                    return issues
    return issues


def validate_world(world: World):
    issues = []

    if config.SIZE_Y != 160:
        issues.append("SIZE_Y must remain 160")

    fx0, fx1 = config.FIELD_BOX["x"]
    fz0, fz1 = config.FIELD_BOX["z"]
    if fx1 - fx0 + 1 < config.FIELD_MIN_CLEAR[0]:
        issues.append("Field x clearance is below 30 blocks")
    if fz1 - fz0 + 1 < config.FIELD_MIN_CLEAR[1]:
        issues.append("Field z clearance is below 22 blocks")

    # Exact center lane: 24x18 (x 24-47, z 31-48 is 24x18) is enforced.
    center_x = 24
    center_z = config.FIELD_BOX["z"][0] + 3
    center_width = config.FIELD_CENTER_LANE[0]
    center_depth = config.FIELD_CENTER_LANE[1]
    if center_x + center_width > config.SIZE_X:
        issues.append("FIELD_CENTER_LANE exceeds the x footprint")
    if center_z + center_depth - 1 > fz1:
        issues.append("FIELD_CENTER_LANE exceeds the field z footprint")

    overhead_issues = _floor_clear(
        world,
        center_x,
        center_x + center_width - 1,
        center_z,
        center_z + center_depth - 1,
        config.GROUND_Y + 2,
        config.FIELD_MIN_OVERHEAD_Y - 1,
    )
    if overhead_issues:
        x, y, z, block = overhead_issues[0]
        issues.append(f"Field center lane is obstructed at ({x}, {y}, {z}) by {block}")

    forbidden = []
    for pos, block in world.blocks.items():
        x, y, z = pos
        if not world.check_reserved(x, y, z, "structure"):
            forbidden.append((pos, block))
            break
    if forbidden:
        pos, block = forbidden[0]
        issues.append(f"Reserved volume received a structure-category write at {pos}: {block}")

    clutter_ratio = world.stats.get("field_clutter_ratio", 0.0)
    if clutter_ratio > 0.12:
        issues.append("Field clutter exceeds 12% of the clear footprint")

    required = {
        "arena_seats": 240,
        "nave_pew_seats": 120,
        "heart_vault_slots": 64,
        "revival_pedestals": 8,
        "prison_cells": 12,
        "totem_niches": 40,
        "infirmary_beds": 16,
    }
    for key, minimum in required.items():
        actual = world.counts.get(key, 0)
        if actual < minimum:
            issues.append(f"{key} below requirement ({actual}/{minimum})")

    return issues


def load_world():
    world = World()
    reserve_great_spaces(world)
    random.seed(config.SEED)
    # Keep the existing foundation/fortification/catacomb/tower stages, but
    # replace the original cramped range and cathedral passes with Stage III.
    foundation_and_field(world)
    curtain_and_moat(world)
    gatehouse(world)
    undercroft(world)
    corner_towers(world)
    build_stage3(world)
    return world


def load_command():
    return f"/structure load {config.NAMESPACE}:{config.STRUCT_NAME} ~ ~-{config.UNDERGROUND} ~"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=f"{config.STRUCT_NAME}.mcstructure")
    parser.add_argument("--skip-validation", action="store_true")
    args = parser.parse_args()

    world = load_world()
    issues = validate_world(world)
    if issues and not args.skip_validation:
        raise SystemExit("Validation failed:\n- " + "\n- ".join(issues))

    export_structure(world, args.output)
    report = {
        "output": args.output,
        "size": [config.SIZE_X, config.SIZE_Y, config.SIZE_Z],
        "blocks_written": len(world.blocks),
        "counts": world.counts,
        "stats": world.stats,
        "load_command": load_command(),
        "validation_issues": issues,
    }
    Path("build_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
