# Resistance Citadel v3 — Lifesteal Edition

A deterministic, Python-first Bedrock `.mcstructure` generator.

## Requirements

```bash
python -m pip install -r requirements.txt
```

## Build

```bash
python build.py
python validate.py
```

This produces:

- `resistance_base.mcstructure`
- `build_report.json`

Load the structure with:

```mcfunction
/structure load medieval:resistance_base ~ ~-32 ~
```

## Output format notes

The exporter writes sparse blocks into the standard Bedrock structure compound with:

- Little-endian NBT
- `block_indices` primary and secondary IntArray layers
- `block_palette` palette entries and block versions
- X-fastest, Z-next, Y-slowest block indexing
- A 64 × 160 × 64 world size

The structure origin remains `(0, 0, 0)`. `GROUND_Y = 32` means the field floor is shifted to the player's feet by loading at `~-32`.

## Validation

`python validate.py` checks:

- The locked `SIZE_Y = 160`
- Field minimum clear dimensions
- The 24 × 18 center lane below `FIELD_MIN_OVERHEAD_Y`
- Reserved-volume writes
- Field clutter ratio
- Required feature/capacity counters

Use `python build.py --skip-validation` only to inspect an intermediate build. Normal builds stop before export when validation fails.
