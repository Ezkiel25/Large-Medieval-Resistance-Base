"""Fixed Resistance sword-through-ring and secondary heart mosaics."""

LOGO_15 = [
    "....KKKKKKK....",
    "..KKK..W..KKK..",
    ".KK...WWW...KK.",
    ".K.....W.....K.",
    "KK.....W.....KK",
    "K..RRRRRRRRR..K",
    "K......R......K",
    "K......R......K",
    "K......R......K",
    "K......R......K",
    "KK.....R.....KK",
    ".K....RRR....K.",
    ".KK...RRR...KK.",
    "..KKK.....KKK..",
    "....KKKKKKK....",
]
LOGO_COLORS = {
    "K": "minecraft:black_concrete",
    "W": "minecraft:white_concrete",
    "R": "minecraft:red_concrete",
}
HEART_9 = [
    ".RRR.RRR.",
    "RWRRRRRRR",
    "RRRRRRRRR",
    "RRRRRRRRR",
    ".RRRRRRR.",
    "..RRRRR..",
    "...RRR...",
    "....R....",
]
HEART_COLORS = {"R": "minecraft:red_concrete", "W": "minecraft:white_concrete"}


def scale(pattern, factor):
    """Nearest-neighbor upscale (factor=2 produces a 30x30 facade emblem)."""
    return [line for row in pattern for line in ["".join(c * factor for c in row)] * factor]
