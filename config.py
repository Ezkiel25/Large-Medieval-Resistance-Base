"""Single source of truth for the Resistance Citadel generator."""

NAMESPACE = "medieval"
STRUCT_NAME = "resistance_base"
TILE = 64
GRID_X = 1
GRID_Z = 1
SIZE_X = TILE * GRID_X
SIZE_Z = TILE * GRID_Z
UNDERGROUND = 32
SURFACE_HEIGHT = 128
SIZE_Y = UNDERGROUND + SURFACE_HEIGHT
GROUND_Y = UNDERGROUND
SLICE_ENABLED = False
MAX_SLICE_Y = 64
SEED = 1337
BLOCK_VERSION = 18153475
CAPACITY = (100, 200)
MIN_LIGHT = 8

# Reserved volumes (x/z are inclusive; y is an inclusive index range).
FIELD_BOX = dict(x=(17, 46), z=(28, 49))
FIELD_MIN_CLEAR = (30, 22)
FIELD_ROOF = "open"
FIELD_MIN_OVERHEAD_Y = GROUND_Y + 24
FIELD_CENTER_LANE = (24, 18)
FIELD_LIGHT_SPACING = 5
NAVE_CLEAR = (11, 13, 40)
UNDERCROFT_CLEAR = (30, 20, 12)
DUEL_DAIS = False
TILT_LISTS = False

BLAST_CORE = "minecraft:reinforced_deepslate"
BLAST_CORE_FALLBACKS = ["minecraft:obsidian", "minecraft:crying_obsidian"]
WALL_CORE_THICKNESS = 3
USE_BEDROCK_CORE = False
MOAT_WIDTH = 3
MOAT_DEPTH = 6
LAVA_INNER_MOAT = False
OUTER_OPENING_MIN_Y = GROUND_Y + 30
BREAKER_IMMUNE = {BLAST_CORE, "minecraft:obsidian", "minecraft:crying_obsidian", "minecraft:bedrock"}

# Geometry for the initial 64x64 tile. Increase GRID_X / GRID_Z to tile the map.
# Buildings may be tuned; never shrink the three reserved spaces.
FIELD_Y_RANGE = (GROUND_Y, SIZE_Y - 1)
NAVE_BOX = dict(x=(25, 39), y=(GROUND_Y, GROUND_Y + 43), z=(15, 27))
UNDERCROFT_BOX = dict(x=(17, 46), y=(3, 17), z=(28, 47))

STONE_VARIANTS = (
    "minecraft:stone_bricks", "minecraft:stone_bricks", "minecraft:stone_bricks",
    "minecraft:cracked_stone_bricks", "minecraft:mossy_stone_bricks", "minecraft:andesite",
)
WOOD = "minecraft:spruce_planks"
DARK_WOOD = "minecraft:dark_oak_planks"
RED = "minecraft:red_concrete"
BLACK = "minecraft:black_concrete"
WHITE = "minecraft:white_concrete"
FLOOR_SAFE = ("minecraft:moss_carpet", "minecraft:brown_carpet", "minecraft:gray_carpet", "minecraft:black_carpet")
