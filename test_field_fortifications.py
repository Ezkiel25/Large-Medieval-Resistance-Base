"""Tests for field and fortification phase II."""

from build import load_world, validate_world
import config


def test_field_reserved_volume():
    world = load_world()
    field = world.reservations[0]
    assert field.name == "field_of_valor"
    assert field.x[1] - field.x[0] + 1 >= config.FIELD_MIN_CLEAR[0]
    assert field.z[1] - field.z[0] + 1 >= config.FIELD_MIN_CLEAR[1]


def test_field_details_outside_center_lane():
    world = load_world()
    cx0 = 24
    cx1 = cx0 + config.FIELD_CENTER_LANE[0] - 1
    cz0 = config.FIELD_BOX["z"][0] + 3
    cz1 = cz0 + config.FIELD_CENTER_LANE[1] - 1
    for pos in world.blocks:
        x, y, z = pos
        assert not (cx0 <= x <= cx1 and cz0 <= z <= cz1 and y >= config.GROUND_Y + 2)


def test_core_validator():
    world = load_world()
    issues = validate_world(world)
    required = {"arena_seats", "nave_pew_seats", "heart_vault_slots", "revival_pedestals",
                "prison_cells", "totem_niches", "infirmary_beds"}
    for key in required:
        assert world.counts.get(key, 0) >= ({"heart_vault_slots": 64, "reviction_pedestals": 8}.get(key, 12))
