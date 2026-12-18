"""A `for` wait over a restart, the 7 day limit and rules on unavailable entities (D-323)."""

from datetime import timedelta

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

from custom_components.heads_up.services import CONDITION_SCHEMA

from .conftest import CreateBanner
from .test_for_template import advance
from .test_rules import WINDOW, add_rule, rule_id, set_state, shown

COND = {"entity_id": WINDOW, "state": "on", "for": 100}
CREATED = "heads_up_banner_created"


async def restart(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
    down: float = 0,
    state: str | None = None,
) -> None:
    """Unload, let time pass, optionally change the entity, set up again."""
    assert await hass.config_entries.async_unload(entry.entry_id)
    freezer.tick(timedelta(seconds=down))
    if state is not None:
        hass.states.async_set(WINDOW, state)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_a_wait_continues_after_a_restart(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await set_state(hass, "on")
    await create(id="w", message="x", condition=COND)
    await advance(hass, freezer, 40)
    await restart(hass, entry, freezer, down=20)
    await advance(hass, freezer, 39)
    assert shown(entry) == []
    await advance(hass, freezer, 2)
    assert shown(entry) == ["w"]


async def test_a_wait_that_ran_out_while_down_shows_at_start(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await set_state(hass, "on")
    await create(id="w", message="x", condition=COND)
    await restart(hass, entry, freezer, down=500)
    await advance(hass, freezer, 1)
    assert shown(entry) == ["w"]


async def test_a_false_condition_after_a_restart_drops_the_wait(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await set_state(hass, "on")
    await create(id="w", message="x", mode="recurring", condition=COND)
    await advance(hass, freezer, 60)
    await restart(hass, entry, freezer, state="off")
    await set_state(hass, "on")
    await advance(hass, freezer, 60)
    assert shown(entry) == []  # a new wait, not the rest of the old one
    await advance(hass, freezer, 41)
    assert shown(entry) == ["w"]


async def test_an_unavailable_entity_after_a_restart_keeps_the_start(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await set_state(hass, "on")
    await create(id="w", message="x", condition=COND)
    await advance(hass, freezer, 60)
    await restart(hass, entry, freezer, state="unavailable")
    await advance(hass, freezer, 30)
    await set_state(hass, "on")
    await advance(hass, freezer, 11)
    assert shown(entry) == ["w"]


async def test_a_second_restart_keeps_the_first_start(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await set_state(hass, "on")
    await create(id="w", message="x", condition=COND)
    await advance(hass, freezer, 40)
    await restart(hass, entry, freezer, state="unavailable")
    await restart(hass, entry, freezer, state="on")
    await advance(hass, freezer, 61)
    assert shown(entry) == ["w"]


async def test_calling_again_starts_the_wait_again(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await set_state(hass, "on")
    await create(id="w", message="x", condition=COND)
    await advance(hass, freezer, 60)
    await restart(hass, entry, freezer)
    await create(id="w", message="y", condition=COND)
    await advance(hass, freezer, 60)
    assert shown(entry) == []


# Watch rules ----------------------------------------------------------------------------


async def test_a_rule_wait_continues_after_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await set_state(hass, "on")
    rule = add_rule(hass, entry, **{"for": 100})
    await hass.async_block_till_done()
    await advance(hass, freezer, 40)
    await restart(hass, entry, freezer)
    await advance(hass, freezer, 61)
    assert shown(entry) == [rule_id(rule)]


async def test_a_rule_shown_before_a_restart_shows_at_once_without_an_event(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await set_state(hass, "on")
    rule = add_rule(hass, entry, **{"for": 100})
    await hass.async_block_till_done()
    await advance(hass, freezer, 101)
    events = async_capture_events(hass, CREATED)
    await restart(hass, entry, freezer)
    assert shown(entry) == [rule_id(rule)]
    assert events == []


async def test_editing_a_rule_starts_the_wait_again(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await set_state(hass, "on")
    rule = add_rule(hass, entry, **{"for": 100})
    await hass.async_block_till_done()
    await advance(hass, freezer, 60)
    hass.config_entries.async_update_subentry(entry, rule, data={**rule.data, "message": "New"})
    await hass.async_block_till_done()
    await advance(hass, freezer, 60)
    assert shown(entry) == []


@pytest.mark.parametrize("bad", ["unavailable", "unknown"])
async def test_a_rule_can_count_unavailable_as_met(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory, bad: str
) -> None:
    await set_state(hass, "off")
    rule = add_rule(hass, entry, treat_unavailable_as="met", **{"for": 100})
    await hass.async_block_till_done()
    await set_state(hass, bad)
    await advance(hass, freezer, 101)
    assert shown(entry) == [rule_id(rule)]
    await set_state(hass, "off")
    assert shown(entry) == []


# The limit ------------------------------------------------------------------------------


def test_for_may_be_seven_days_and_no_longer() -> None:
    assert CONDITION_SCHEMA({"entity_id": WINDOW, "for": {"days": 7}})["for"] == 7 * 86400
    with pytest.raises(Exception, match="7 days"):
        CONDITION_SCHEMA({"entity_id": WINDOW, "for": {"days": 7, "seconds": 1}})


async def test_a_wait_that_ran_out_is_shown_only_once_home_assistant_has_started(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await set_state(hass, "on")
    await create(id="w", message="x", condition=COND)
    assert await hass.config_entries.async_unload(entry.entry_id)
    freezer.tick(timedelta(seconds=500))
    hass.set_state(CoreState.starting)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert shown(entry) == []
    hass.set_state(CoreState.running)
    hass.bus.async_fire(EVENT_HOMEASSISTANT_STARTED)
    await hass.async_block_till_done()
    assert shown(entry) == ["w"]
