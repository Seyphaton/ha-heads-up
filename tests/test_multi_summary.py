"""One watch rule for many entities, shown as one summary banner (DESIGN §33.6, D-329)."""

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

from custom_components.heads_up.hub.transitions import BannerTransition, Kind, Reason

from .test_for_template import advance
from .test_multi_rules import CLEARED, CREATED, add, battery, messages, reload
from .test_rules import USER, rule_id

UPDATED = "heads_up_banner_updated"


async def summary(hass: HomeAssistant, entry: MockConfigEntry, **extra: object):
    return await add(hass, entry, **{"show": "summary", "message": "{count} low: {names}", **extra})


async def appear(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, name: str, value: int
) -> None:
    """A new entity: the rule follows it after a second."""
    await battery(hass, name, value)
    await advance(hass, freezer, 2)


def kinds(seen: list[BannerTransition]) -> list[tuple[Kind, str | None]]:
    return [(t.kind, t.reason) for t in seen]


async def test_one_banner_stands_for_all_matches(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 10)
    await battery(hass, "remote", 90)
    rule = await summary(hass, entry)
    banners = entry.runtime_data.visible(USER)
    assert [b["id"] for b in banners] == [rule_id(rule)]
    assert banners[0]["message"] == "2 low: door battery, window battery"


async def test_names_stop_at_ten_and_count_the_rest(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    for number in range(13):
        await battery(hass, f"s{number:02}", 5)
    await summary(hass, entry)
    assert messages(entry) == [
        "13 low: s00 battery, s01 battery, s02 battery, s03 battery, s04 battery, "
        "s05 battery, s06 battery, s07 battery, s08 battery, s09 battery and 3 more"
    ]


async def test_the_summary_is_hidden_while_nothing_matches(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 90)
    await summary(hass, entry)
    assert messages(entry) == []
    await battery(hass, "door", 5)
    assert messages(entry) == ["1 low: door battery"]
    await battery(hass, "door", 90)
    assert messages(entry) == []


async def test_an_entity_that_leaves_changes_the_text_only(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    await summary(hass, entry)
    seen: list[BannerTransition] = []
    entry.runtime_data.subscribe_transitions(seen.append)
    events = async_capture_events(hass, CREATED)
    await battery(hass, "window", 90)
    assert messages(entry) == ["1 low: door battery"]
    assert kinds(seen) == [(Kind.UPDATED, None)]
    assert events == []


async def test_members_never_reach_the_hub_or_the_bus(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    seen: list[BannerTransition] = []
    entry.runtime_data.subscribe_transitions(seen.append)
    created = async_capture_events(hass, CREATED)
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    rule = await summary(hass, entry)
    assert {t.banner.id for t in seen} == {rule_id(rule)}
    assert [e.data["id"] for e in created] == [rule_id(rule)]
    assert "entity_id" not in created[0].data


async def test_saving_the_rule_announces_one_summary_not_one_per_entity(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    for number in range(8):
        await battery(hass, f"s{number}", 5)
    seen: list[BannerTransition] = []
    entry.runtime_data.subscribe_transitions(seen.append)
    await summary(hass, entry)
    assert kinds(seen) == [(Kind.BECAME_VISIBLE, None)]


async def test_a_new_entity_renews_a_shown_summary(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await battery(hass, "door", 5)
    await summary(hass, entry)
    seen: list[BannerTransition] = []
    entry.runtime_data.subscribe_transitions(seen.append)
    updated = async_capture_events(hass, UPDATED)
    await appear(hass, freezer, "window", 5)
    assert messages(entry) == ["2 low: door battery, window battery"]
    assert kinds(seen) == [(Kind.HIDDEN, Reason.CONDITION), (Kind.BECAME_VISIBLE, None)]
    assert len(updated) == 1


async def test_a_new_entity_shows_a_dismissed_summary_again(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await battery(hass, "door", 5)
    await summary(hass, entry)
    entry.runtime_data.dismiss(entry.runtime_data.visible(USER)[0]["id"], USER)
    assert messages(entry) == []
    await appear(hass, freezer, "window", 5)
    assert messages(entry) == ["2 low: door battery, window battery"]


async def test_an_entity_that_leaves_does_not_show_a_dismissed_summary(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    await summary(hass, entry)
    entry.runtime_data.dismiss(entry.runtime_data.visible(USER)[0]["id"], USER)
    await battery(hass, "window", 90)
    assert messages(entry) == []


async def test_a_new_entity_ends_a_snooze_at_once(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await battery(hass, "door", 5)
    await summary(hass, entry, snoozable=True)
    banner = entry.runtime_data.visible(USER)[0]["id"]
    entry.runtime_data.snooze(banner, USER, 3600)
    assert messages(entry) == []
    await appear(hass, freezer, "window", 5)
    assert len(messages(entry)) == 1


async def test_a_new_entity_clears_the_acknowledgement(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await battery(hass, "door", 5)
    rule = await summary(hass, entry)
    banner = entry.runtime_data.rules[rule_id(rule)]
    banner.acknowledged_by.append(USER)
    await appear(hass, freezer, "window", 5)
    assert banner.acknowledged_by == []


async def test_an_entity_that_left_and_came_back_counts_as_new(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    await summary(hass, entry)
    await battery(hass, "window", 90)
    entry.runtime_data.dismiss(entry.runtime_data.visible(USER)[0]["id"], USER)
    await battery(hass, "window", 5)
    assert len(messages(entry)) == 1


async def test_the_counted_set_survives_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    rule = await summary(hass, entry)
    seen: list[BannerTransition] = []
    await reload(hass, entry)
    entry.runtime_data.subscribe_transitions(seen.append)
    assert entry.runtime_data._matched[rule_id(rule)] == ["sensor.door_battery"]
    await battery(hass, "door", 4)  # the same entity again is not new
    assert seen == []


async def test_a_dismissed_summary_stays_dismissed_over_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await battery(hass, "door", 5)
    await summary(hass, entry)
    entry.runtime_data.dismiss(entry.runtime_data.visible(USER)[0]["id"], USER)
    await reload(hass, entry)
    assert messages(entry) == []
    await appear(hass, freezer, "window", 5)
    assert len(messages(entry)) == 1


async def test_an_entity_that_joined_while_stopped_is_not_announced_at_start(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await summary(hass, entry)
    assert await hass.config_entries.async_unload(entry.entry_id)
    await battery(hass, "window", 5)
    created = async_capture_events(hass, CREATED)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert messages(entry) == ["2 low: door battery, window battery"]
    assert created == []


async def test_switching_to_a_summary_takes_back_the_single_banners(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    rule = await add(hass, entry)
    assert len(messages(entry)) == 2
    cleared = async_capture_events(hass, CLEARED)
    hass.config_entries.async_update_subentry(
        entry, rule, data={**rule.data, "show": "summary", "message": "{count} low"}
    )
    await hass.async_block_till_done()
    assert messages(entry) == ["2 low"]
    assert len(cleared) == 2


async def test_switching_back_to_one_banner_each(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    rule = await summary(hass, entry)
    data = {k: v for k, v in rule.data.items() if k != "show"}
    hass.config_entries.async_update_subentry(entry, rule, data={**data, "message": "{name}"})
    await hass.async_block_till_done()
    assert messages(entry) == ["door battery", "window battery"]
    assert entry.runtime_data._matched == {}


async def test_turning_the_rule_off_hides_the_summary(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    rule = await summary(hass, entry)
    hass.config_entries.async_update_subentry(entry, rule, data={**rule.data, "enabled": False})
    await hass.async_block_till_done()
    assert messages(entry) == []
    assert entry.runtime_data._matched == {}


async def test_for_waits_before_an_entity_counts(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await battery(hass, "door", 5)
    await summary(hass, entry, **{"for": 120})
    assert messages(entry) == []
    await advance(hass, freezer, 121)
    assert messages(entry) == ["1 low: door battery"]


async def test_the_counts_for_the_panel(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    await battery(hass, "remote", 90)
    rule = await summary(hass, entry)
    assert entry.runtime_data.rule_counts(rule_id(rule)) == (1, 3, 0)


async def test_the_summary_is_not_limited_to_fifty(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    for number in range(55):
        await battery(hass, f"s{number:02}", 5)
    await summary(hass, entry)
    assert messages(entry)[0].startswith("55 low: ")


async def test_a_template_in_the_text_gets_the_count(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    await summary(hass, entry, message="{{ count }} entities, e.g. {names}")
    assert messages(entry) == ["2 entities, e.g. door battery, window battery"]
