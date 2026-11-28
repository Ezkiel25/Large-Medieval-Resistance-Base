# Resistance Citadel v3 — Lifesteal Edition

A deterministic, Python-first generator for a Bedrock Edition `.mcstructure` build. The initial implementation is organized into configuration, protected-space handling, construction passes, export, and validation modules.

## Build

```bash
python -m pip install -r requirements.txt
python build.py
```

This writes `resistance_base.mcstructure` and `build_report.json`. Load it with the origin at the player's feet:

```mcfunction
/structure load medieval:resistance_base ~ ~-32 ~
```

Run `python validate.py` for the geometry/capacity checks without exporting. `python build.py --skip-validation` is available for inspecting an intermediate build; validation failures are otherwise fatal.

## Project layout

- `config.py` — locked dimensions, palette, reservations and tweakable settings.
- `logo.py` — final sword-through-ring and heart patterns.
- `world.py` — sparse block world and `reserve()` / `check_reserved()` write guard.
- `builders.py` — seeded construction passes and capacity counters.
- `build.py` — structure NBT export and validation.

## Scope and next steps

This is the first procedural pass, not a finished hand-authored showcase. It establishes protected voids, the field floor and emblem, major fortress silhouettes, crypt/cathedral features, and a validatable/exportable build workflow. Room-level furnishing, exact walkability/light-level simulation, richer structural detailing, and in-game Bedrock load testing should be iterated against the generated file. No scripts or gameplay mechanics are included.
