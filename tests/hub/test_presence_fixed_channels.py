"""A Presence policy holds a custom channel with one destination for the household (D-319)."""

from typing import Any

import pytest
from homeassistant.core import HomeAssistant, ServiceCall
from pytest_homeassistant_custom_component.common import MockConfigEntry

from ..test_rules import add_rule, set_state
from .conftest import AddDevice
from .helpers import settle
from .policy_support import add_policy, make_household, move
from .test_custom_channels import TV, add_channel, call, reasons, tv  # noqa: F401


@pytest.fixture
def options() -> dict[str, Any]:
    return {"policy_mode": "all", "presence_debounce_seconds": 0}


async def empty_house(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice, **policy: Any
) -> None:
    await make_household(hass, mobile_app_device)
    await add_channel(hass, entry)
    await add_policy(hass, entry, "On arrival", type="presence", channels=[TV], **policy)
    move(hass, "person.anna", "not_home")
    move(hass, "person.ben", "not_home")


async def test_it_waits_until_somebody_comes_home(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    tv: list[ServiceCall],  # noqa: F811
) -> None:
    await empty_house(hass, entry, mobile_app_device)
    await call(hass, entry)
    assert not tv
    assert ("held", "presence") in reasons(entry)
    move(hass, "person.ben", "home")
    await settle(hass, entry)
    assert len(tv) == 1
    assert ("sent", None) in reasons(entry)


async def test_it_goes_out_at_once_while_somebody_is_home(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    tv: list[ServiceCall],  # noqa: F811
) -> None:
    await empty_house(hass, entry, mobile_app_device)
    move(hass, "person.anna", "home")
    await call(hass, entry)
    assert len(tv) == 1


async def test_it_is_dropped_while_nobody_is_home_when_the_policy_drops(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    tv: list[ServiceCall],  # noqa: F811
) -> None:
    await empty_house(hass, entry, mobile_app_device, presence_then="drop")
    await call(hass, entry)
    move(hass, "person.ben", "home")
    await settle(hass, entry)
    assert not tv
    assert ("skipped", "presence") in reasons(entry)


async def test_somebody_at_home_can_be_the_reason_to_hold_it(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    tv: list[ServiceCall],  # noqa: F811
) -> None:
    await empty_house(hass, entry, mobile_app_device, household_who="somebody", max_wait=0)
    move(hass, "person.anna", "home")
    await call(hass, entry)
    assert not tv  # held while somebody is home
    move(hass, "person.anna", "not_home")
    await settle(hass, entry)
    assert len(tv) == 1


async def test_a_policy_with_no_channel_chosen_leaves_it_alone(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    tv: list[ServiceCall],  # noqa: F811
) -> None:
    await make_household(hass, mobile_app_device)
    await add_channel(hass, entry)
    await add_policy(hass, entry, "Away", type="presence")
    move(hass, "person.anna", "not_home")
    move(hass, "person.ben", "not_home")
    await call(hass, entry)
    assert len(tv) == 1


async def test_unknown_presence_sends_it_at_once(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    tv: list[ServiceCall],  # noqa: F811
) -> None:
    await empty_house(hass, entry, mobile_app_device)
    move(hass, "person.anna", "unknown")
    move(hass, "person.ben", "unavailable")
    await call(hass, entry)
    assert len(tv) == 1


async def test_a_watch_rule_message_is_held_like_an_action_message(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    tv: list[ServiceCall],  # noqa: F811
) -> None:
    await empty_house(hass, entry, mobile_app_device)
    await add_policy(hass, entry, "To the TV", type="deliver", channels=[TV])
    await set_state(hass, "on")
    add_rule(hass, entry)
    await settle(hass, entry)
    assert not tv
    move(hass, "person.ben", "home")
    await settle(hass, entry)
    assert len(tv) == 1


async def test_a_message_that_ended_is_not_announced_on_arrival(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    tv: list[ServiceCall],  # noqa: F811
) -> None:
    await empty_house(hass, entry, mobile_app_device)
    await add_policy(hass, entry, "To the TV", type="deliver", channels=[TV])
    await set_state(hass, "on")
    add_rule(hass, entry)
    await settle(hass, entry)
    await set_state(hass, "off")  # the condition ended while nobody was home
    await settle(hass, entry)
    move(hass, "person.ben", "home")
    await settle(hass, entry)
    assert not tv
