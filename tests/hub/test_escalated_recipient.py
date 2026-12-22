"""A person reached only by an escalation can act like the people of the call (D-331)."""

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

from custom_components.heads_up.manager import HeadsUpError

from ..test_rules import WINDOW, add_rule, rule_id
from .conftest import AddDevice
from .helpers import fire_app_action, settle
from .policy_support import (
    ESCALATION,
    REMINDER,
    Household,
    add_policy,
    make_household,
    pushes,
    send,
    trace,
    wait,
)
from .test_popup_channel import ids, popups

BOTH: dict[str, Any] = {
    **ESCALATION,
    "channels": ["push", "popup"],
    "targets": {
        "push": {"recipients": ["person.ben"]},
        "popup": {"recipients": ["person.ben"]},
    },
}


@pytest.fixture
async def home(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    freezer: FrozenDateTimeFactory,
) -> Household:
    """A message to Anna alone that has just been escalated to Ben, with a reminder running."""
    found = await make_household(hass, mobile_app_device)
    await add_policy(hass, entry, "Water", **BOTH)
    await add_policy(hass, entry, "Nag", **REMINDER)
    await send(
        hass,
        entry,
        to={c: {"recipients": ["person.anna"]} for c in ("banner", "push")},
        snooze="user",
        actions=[{"key": "seen", "label": "Seen"}],
    )
    with pytest.raises(HeadsUpError):  # not before the escalation reached them
        entry.runtime_data.acknowledge("m", "ben-id")
    await wait(hass, entry, freezer, 6)
    assert ids(entry, "ben-id") == ["m"] and len(pushes(found.ben)) == 1
    return found


@pytest.mark.parametrize("where", ["popup", "push"])
async def test_their_acknowledgement_stops_the_reminders_for_everyone(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    home: Household,
    freezer: FrozenDateTimeFactory,
    where: str,
) -> None:
    if where == "popup":
        entry.runtime_data.acknowledge("m", "ben-id")
    else:
        await fire_app_action(hass, "hu:m:person.ben:ack", user_id="ben-id")
    await settle(hass, entry)
    assert entry.runtime_data.banners["m"].acknowledged_by == ["ben-id"]
    before = len(pushes(home.anna)), len(pushes(home.ben))
    await wait(hass, entry, freezer, 30)
    assert (len(pushes(home.anna)), len(pushes(home.ben))) == before


async def test_they_can_dismiss_it_for_themselves(
    hass: HomeAssistant, entry: MockConfigEntry, home: Household
) -> None:
    entry.runtime_data.dismiss("m", "ben-id")
    await settle(hass, entry)
    assert entry.runtime_data.banners["m"].dismissed_by == ["ben-id"]
    assert ids(entry, "ben-id") == []
    assert [b["id"] for b in entry.runtime_data.visible("anna-id")] == ["m"]


async def test_they_can_snooze_it(
    hass: HomeAssistant, entry: MockConfigEntry, home: Household, freezer: FrozenDateTimeFactory
) -> None:
    entry.runtime_data.snooze("m", "ben-id", entry.runtime_data.quick_snooze_seconds)
    await settle(hass, entry)
    assert ids(entry, "ben-id") == []
    await wait(hass, entry, freezer, 16)
    assert ids(entry, "ben-id") == ["m"]


async def test_they_can_press_a_button_of_the_message(
    hass: HomeAssistant, entry: MockConfigEntry, home: Household
) -> None:
    events = async_capture_events(hass, "heads_up_banner_action")
    entry.runtime_data.press("m", "ben-id", "seen", "popup")
    await hass.async_block_till_done()
    assert [(e.data["key"], e.data["person"]) for e in events] == [("seen", "person.ben")]


async def test_the_card_does_not_show_them_the_banner(
    entry: MockConfigEntry, home: Household
) -> None:
    assert entry.runtime_data.visible("ben-id") == []


async def test_a_stranger_still_cannot_act(entry: MockConfigEntry, home: Household) -> None:
    manager = entry.runtime_data
    for act in (
        lambda: manager.acknowledge("m", "stranger"),
        lambda: manager.dismiss("m", "stranger"),
        lambda: manager.snooze("m", "stranger", manager.quick_snooze_seconds),
        lambda: manager.press("m", "stranger", "seen"),
    ):
        with pytest.raises(HeadsUpError):
            act()


async def test_an_open_popup_loses_the_button_when_somebody_else_acknowledges(
    hass: HomeAssistant, entry: MockConfigEntry, home: Household
) -> None:
    seen: list[bool] = []
    channel = entry.runtime_data.hub.channels.get("popup")
    channel.subscribe(lambda: seen.append(popups(entry, "ben-id")[0]["ack"]))
    assert popups(entry, "ben-id")[0]["ack"] is True
    entry.runtime_data.acknowledge("m", "anna-id")
    await settle(hass, entry)
    assert seen and seen[-1] is False


async def test_the_push_of_a_rule_message_can_be_acknowledged(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    freezer: FrozenDateTimeFactory,
) -> None:
    phones = await make_household(hass, mobile_app_device)
    await add_policy(hass, entry, "Water", **ESCALATION)
    hass.states.async_set(WINDOW, "on")
    sub = add_rule(hass, entry, severity="critical", people=["person.anna"])
    await settle(hass, entry)
    await wait(hass, entry, freezer, 6)
    assert len(pushes(phones.ben)) == 1
    action = next(
        a["action"]
        for a in pushes(phones.ben)[0].data["data"]["actions"]
        if a["action"].endswith(":ack")
    )
    await fire_app_action(hass, action, user_id="ben-id")
    await settle(hass, entry)
    assert entry.runtime_data.rules[rule_id(sub)].acknowledged_by == ["ben-id"], trace(entry)


async def test_a_phone_without_a_person_acknowledges_for_its_own_user_only(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    freezer: FrozenDateTimeFactory,
) -> None:
    await make_household(hass, mobile_app_device)
    spare = await mobile_app_device("Spare phone", user_id="spare-id")
    device = spare.device_id
    await add_policy(
        hass, entry, "Water", **{**ESCALATION, "targets": {"push": {"recipients": [device]}}}
    )
    await send(hass, entry, to={c: {"recipients": ["person.anna"]} for c in ("banner", "push")})
    await wait(hass, entry, freezer, 6)
    assert len(pushes(spare)) == 1
    with pytest.raises(HeadsUpError):
        entry.runtime_data.acknowledge("m", "ben-id")
    entry.runtime_data.acknowledge("m", "spare-id")
    assert entry.runtime_data.banners["m"].acknowledged_by == ["spare-id"]
