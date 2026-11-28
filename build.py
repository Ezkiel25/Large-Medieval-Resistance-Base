"""Build and export a deterministic Bedrock .mcstructure file."""
import argparse
import json
from pathlib import Path

import nbtlib
from nbtlib import tag

import config
from builders import build_all
from world import World, reserve_great_spaces


def make_nbt(world, x_offset=0, y_offset=0, z_offset=0, size=None):
    """Create a Bedrock little-endian structure NBT compound from sparse blocks."""
    sx, sy, sz = size or (config.SIZE_X, config.SIZE_Y, config.SIZE_Z)
    names = ["minecraft:air"]
    lookup = {names[0]: 0}
    blocks = ["minecraft:air"] * (sx * sy * sz)
    for (x, y, z), block in world.blocks.items():
        lx, ly, lz = x-x_offset, y-y_offset, z-z_offset
        if 0 <= lx < sx and 0 <= ly < sy and 0 <= lz < sz:
            if block not in lookup:
                lookup[block] = len(names)
                names.append(block)
            blocks[lx + lz*sx + ly*sx*sz] = block
    palette = tag.List[tag.Compound]()
    for block in names:
        palette.append(tag.Compound({
            "name": tag.String(block),
            "states": tag.Compound(),
            "version": tag.Int(config.BLOCK_VERSION),
        }))
    structure = tag.Compound({
        "block_indices": tag.List[tag.List[tag.IntArray]]([
            tag.List[tag.IntArray]([tag.IntArray([lookup[b] for b in blocks])]),
            tag.List[tag.IntArray]([tag.IntArray([-1] * (sx*sy*sz))]),
        ]),
        "entities": tag.List[tag.Compound](),
        "palette": tag.Compound({
            "default": tag.Compound({
                "block_palette": palette,
                "block_position_data": tag.Compound(),
            })
        }),
    })
    return tag.Compound({
        "format_version": tag.Int(1),
        "size": tag.List[tag.Int]([tag.Int(sx), tag.Int(sy), tag.Int(sz)]),
        "structure_world_origin": tag.IntArray([0, 0, 0]),
        "structure": structure,
    })


def export_structure(world, path, x_offset=0, y_offset=0, z_offset=0, size=None):
    root = make_nbt(world, x_offset, y_offset, z_offset, size)
    nbtlib.File(root, gzipped=False, byteorder="little").save(path, gzipped=False)


def validate_world(world):
    issues = []
    if config.SIZE_Y != 160:
        issues.append("SIZE_Y must remain 160")
    # Minimum uninterrupted field dimensions and center lane.
    fx, fz = config.FIELD_BOX["x"], config.FIELD_BOX["z"]
    if fx[1]-fx[0]+1 < config.FIELD_MIN_CLEAR[0] or fz[1]-fz[0]+1 < config.FIELD_MIN_CLEAR[1]:
        issues.append("Field does not meet minimum clear dimensions")
    for x in range(24, 48):
        for z in range(30, 48):
            for y in range(config.GROUND_Y+2, config.GROUND_Y+config.FIELD_MIN_OVERHEAD_Y-config.GROUND_Y):
                if world.blocks.get((x, y, z), "minecraft:air") not in ("minecraft:air",):
                    issues.append("Field center lane has an overhead obstruction")
                    return issues
    forbidden = []
    for pos, block in world.blocks.items():
        if not world.check_reserved(*pos, category="structure") and block != "minecraft:air":
            # Explicitly allowed feature categories are enforced at write time; this catches accidental default writes.
            forbidden.append(pos)
            break
    if forbidden:
        issues.append(f"Reserved volume contains a default-category write at {forbidden[0]}")
    if world.stats.get("field_clutter_ratio", 0) > 0.12:
        issues.append("Field clutter exceeds 12% of the clear footprint")
    required = {"arena_seats": 240, "nave_pew_seats": 120, "heart_vault_slots": 64,
                "revival_pedestals": 8, "prison_cells": 12, "totem_niches": 40,
                "infirmary_beds": 16}
    for key, minimum in required.items():
        if world.counts.get(key, 0) < minimum:
            issues.append(f"{key} below requirement ({world.counts.get(key, 0)}/{minimum})")
    return issues


def load_world():
    world = World()
    reserve_great_spaces(world)
    build_all(world)
    return world


def commands():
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
    report = {"output": args.output, "size": [config.SIZE_X, config.SIZE_Y, config.SIZE_Z],
              "blocks_written": len(world.blocks), "counts": world.counts,
              "stats": world.stats, "load_command": commands(), "validation_issues": issues}
    Path("build_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
