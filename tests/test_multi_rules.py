"""One watch rule for many entities, one banner per match (DESIGN §33, D-326)."""

from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.auth.models import User
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

from custom_components.heads_up.matching import instance_id, match_entities, rule_key

from .conftest import CreateBanner
from .test_for_template import advance
from .test_rules import USER, add_rule, rule_id

CREATED = "heads_up_banner_created"
CLEARED = "heads_up_banner_cleared"


def many(**extra: Any) -> dict[str, Any]:
    return {
        "entity_id": None,
        "entity_pattern": "sensor.*_battery",
        "operator": "below",
        "state": ["15"],
        "message": "{name} is at {state}",
        "dismissible": True,
        **extra,
    }


async def battery(hass: HomeAssistant, name: str, value: Any, **attrs: Any) -> None:
    hass.states.async_set(f"sensor.{name}_battery", str(value), attrs)
    await hass.async_block_till_done()


def messages(entry: MockConfigEntry, user_id: str = USER) -> list[str]:
    return sorted(b["message"] for b in entry.runtime_data.visible(user_id))


async def add(hass: HomeAssistant, entry: MockConfigEntry, **data: Any):
    rule = add_rule(hass, entry, **many(**data))
    await hass.async_block_till_done()
    return rule


async def reload(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_each_match_gets_its_own_banner(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "remote", 90)
    await battery(hass, "window", 10)
    await add(hass, entry)
    assert messages(entry) == ["door battery is at 5", "window battery is at 10"]


async def test_saving_a_rule_fires_an_event_per_match_with_its_entity(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 10)
    events = async_capture_events(hass, CREATED)
    await add(hass, entry)
    assert sorted(e.data["entity_id"] for e in events) == [
        "sensor.door_battery",
        "sensor.window_battery",
    ]


async def test_an_entity_that_appears_later_is_watched(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await add(hass, entry)
    await battery(hass, "door", 5)
    await advance(hass, freezer, 2)
    assert messages(entry) == ["door battery is at 5"]


async def test_a_match_that_recovers_leaves_the_others(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 10)
    await add(hass, entry)
    await battery(hass, "door", 100)
    assert messages(entry) == ["window battery is at 10"]


async def test_a_label_and_an_exclude_list_narrow_the_set(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    label = lr.async_get(hass).async_create("watched")
    registry = er.async_get(hass)
    for name in ("door", "window", "remote"):
        item = registry.async_get_or_create(
            "sensor", "test", name, suggested_object_id=f"{name}_battery"
        )
        if name != "remote":
            registry.async_update_entity(item.entity_id, labels={label.label_id})
    spec = {
        "entity_pattern": "sensor.*_battery",
        "labels": [label.label_id],
        "exclude_entities": ["sensor.window_battery"],
    }
    assert match_entities(hass, spec) == ["sensor.door_battery"]


async def test_area_and_device_class_also_match_through_the_device(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    area = ar.async_get(hass).async_create("Hall")
    other = MockConfigEntry(domain="test")
    other.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=other.entry_id, identifiers={("test", "d")}
    )
    dr.async_get(hass).async_update_device(device.id, area_id=area.id)
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor",
        "test",
        "a",
        suggested_object_id="hall",
        device_id=device.id,
        original_device_class="battery",
    )
    registry.async_get_or_create("sensor", "test", "b", suggested_object_id="loose")
    assert match_entities(hass, {"areas": [area.id], "device_classes": ["battery"]}) == [
        "sensor.hall"
    ]


async def test_disabled_and_own_entities_never_match(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    er.async_get(hass).async_get_or_create(
        "sensor",
        "test",
        "off",
        suggested_object_id="off_battery",
        disabled_by=er.RegistryEntryDisabler.USER,
    )
    assert match_entities(hass, {"entity_pattern": "sensor.*"}) == []


async def test_a_renamed_entity_keeps_its_banner_id(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    registry = er.async_get(hass)
    item = registry.async_get_or_create(
        "sensor", "test", "door", suggested_object_id="door_battery"
    )
    rule = rule_id(add_rule(hass, entry, **many()))
    before = instance_id(hass, rule, "sensor.door_battery")
    registry.async_update_entity(item.entity_id, new_entity_id="sensor.front_battery")
    assert instance_id(hass, rule, "sensor.front_battery") == before
    assert len(before) <= 44  # the push tag stays within 64 bytes
    assert rule_key(before) == rule


async def test_a_dismissal_stays_over_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry, hass_admin_user: User
) -> None:
    await battery(hass, "door", 5)
    await add(hass, entry)
    user = hass_admin_user.id
    banner = entry.runtime_data.visible(user)[0]["id"]
    entry.runtime_data.dismiss(banner, user)
    await reload(hass, entry)
    assert messages(entry, user) == []


async def test_a_dismissal_ends_when_the_entity_stops_matching(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await add(hass, entry)
    banner = entry.runtime_data.visible(USER)[0]["id"]
    entry.runtime_data.dismiss(banner, USER)
    await battery(hass, "door", 100)
    await battery(hass, "door", 5)
    assert messages(entry) == ["door battery is at 5"]


async def test_a_dismissal_outlasts_an_unavailable_entity(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await add(hass, entry)
    banner = entry.runtime_data.visible(USER)[0]["id"]
    entry.runtime_data.dismiss(banner, USER)
    await battery(hass, "door", "unavailable")
    await battery(hass, "door", 5)
    assert messages(entry) == []


async def test_at_most_50_banners_show_and_a_free_place_is_filled(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    for number in range(53):
        await battery(hass, f"s{number:02}", 5)
    rule = await add(hass, entry)
    assert len(messages(entry)) == 50
    assert entry.runtime_data.rule_counts(rule_id(rule)) == (50, 53, 3)
    await battery(hass, "s00", 100)
    assert len(messages(entry)) == 50
    assert "s50 battery is at 5" in messages(entry)
    assert entry.runtime_data.rule_counts(rule_id(rule)) == (50, 53, 2)


async def test_turning_the_rule_off_removes_all_its_banners(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    rule = await add(hass, entry)
    events = async_capture_events(hass, CLEARED)
    hass.config_entries.async_update_subentry(entry, rule, data={**rule.data, "enabled": False})
    await hass.async_block_till_done()
    assert messages(entry) == []
    assert len(events) == 2


async def test_nothing_is_announced_at_start(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await battery(hass, "door", 5)
    await add(hass, entry)
    events = async_capture_events(hass, CREATED)
    await reload(hass, entry)
    assert messages(entry) == ["door battery is at 5"]
    assert events == []


async def test_a_template_in_the_message_gets_the_entity(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await add(hass, entry, message="{{ entity_id }} is {state}")
    assert messages(entry) == ["sensor.door_battery is 5"]


async def test_a_state_value_is_not_rendered_as_a_template(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner
) -> None:
    await battery(hass, "door", "{{ 1 + 1 }}")
    await add(hass, entry, operator="contains", state=["1"], message="value {state}")
    assert messages(entry) == ["value {{ 1 + 1 }}"]
