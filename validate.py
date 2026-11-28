"""Validate the generated world without writing an .mcstructure file."""
from build import load_world, validate_world


def main():
    world = load_world()
    issues = validate_world(world)

    print(f"Checked {len(world.blocks):,} sparse placements.")
    if issues:
        for issue in issues:
            print(f"FAIL: {issue}")
        raise SystemExit(1)

    print("Validation passed.")
    print("Reported capacity counts:")
    for name, count in sorted(world.counts.items()):
        print(f"  {name}: {count}")


if __name__ == "__main__":
    main()
