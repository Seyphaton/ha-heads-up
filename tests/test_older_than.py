"""The `older_than` operator: the age of a timestamp (D-326)."""

from datetime import timedelta
from typing import Any

import pytest
import voluptuous as vol
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.heads_up.services import CONDITION_SCHEMA

from .conftest import CreateBanner
from .test_for_template import advance
from .test_rules import add_rule, rule_id, shown

SEEN = "sensor.door_last_seen"
HOUR = 3600


def ago(seconds: float) -> str:
    return (dt_util.utcnow() - timedelta(seconds=seconds)).isoformat()


async def seen(hass: HomeAssistant, value: str, **attrs: Any) -> None:
    hass.states.async_set(SEEN, value, attrs)
    await hass.async_block_till_done()


def cond(**extra: Any) -> dict[str, Any]:
    return {"entity_id": SEEN, "operator": "older_than", "state": {"hours": 1}, **extra}


@pytest.mark.parametrize("state", [{"hours": 1}, "01:00:00", "3600", ["3600"]])
def test_the_age_is_stored_as_seconds(state: Any) -> None:
    assert CONDITION_SCHEMA(cond(state=state))["state"] == ["3600"]


@pytest.mark.parametrize("state", [{"seconds": 30}, {"days": 366}, "soon", ["1", "2"]])
def test_an_age_outside_the_limits_is_rejected(state: Any) -> None:
    with pytest.raises(vol.Invalid):
        CONDITION_SCHEMA(cond(state=state))


def test_an_age_needs_a_state() -> None:
    with pytest.raises(vol.Invalid):
        CONDITION_SCHEMA({"entity_id": SEEN, "operator": "older_than"})


def test_a_mapping_is_rejected_for_other_operators() -> None:
    with pytest.raises(vol.Invalid):
        CONDITION_SCHEMA({"entity_id": SEEN, "state": {"hours": 1}})


async def test_an_old_timestamp_shows_the_banner(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner
) -> None:
    await seen(hass, ago(2 * HOUR))
    await create(id="o", message="x", condition=cond())
    assert shown(entry) == ["o"]


async def test_the_banner_shows_when_the_timestamp_gets_old_enough(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await seen(hass, ago(0))
    await create(id="o", message="x", condition=cond())
    await advance(hass, freezer, HOUR - 5)
    assert shown(entry) == []
    await advance(hass, freezer, 6)
    assert shown(entry) == ["o"]


async def test_a_newer_timestamp_hides_the_banner(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner
) -> None:
    await seen(hass, ago(2 * HOUR))
    await create(id="o", message="x", mode="recurring", condition=cond())
    await seen(hass, ago(0))
    assert shown(entry) == []


@pytest.mark.parametrize("value", ["never", "1700000000", "20200101", "on"])
async def test_a_value_that_is_no_timestamp_is_false(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner, value: str
) -> None:
    await seen(hass, value)
    await create(id="o", message="x", condition=cond())
    assert shown(entry) == []


async def test_the_timestamp_can_be_an_attribute(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner
) -> None:
    await seen(hass, "ok", last_seen=ago(2 * HOUR))
    await create(id="o", message="x", condition=cond(attribute="last_seen"))
    assert shown(entry) == ["o"]


async def test_the_age_counts_on_over_a_restart(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await seen(hass, ago(0))
    await create(id="o", message="x", condition=cond())
    assert await hass.config_entries.async_unload(entry.entry_id)
    freezer.tick(timedelta(seconds=HOUR + 1))
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert shown(entry) == ["o"]


async def test_a_watch_rule_uses_the_age(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    await seen(hass, ago(0))
    rule = add_rule(hass, entry, entity_id=SEEN, operator="older_than", state=["3600"])
    await hass.async_block_till_done()
    assert shown(entry) == []
    await advance(hass, freezer, HOUR + 1)
    assert shown(entry) == [rule_id(rule)]
