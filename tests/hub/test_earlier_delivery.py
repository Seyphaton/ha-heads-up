"""An update that is held, skipped or fails leaves the earlier delivery with the recipient: a
clear, a dismissal and a button press still find it (D-313)."""

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.heads_up.const import DOMAIN

from ..test_restart import restart
from ..test_rules import add_rule, set_state
from .conftest import AddDevice
from .helpers import FakeDevice, PersistentCapture, fire_app_action, set_person, settle
from .policy_support import QUIET, add_policy, pushes, wait

ANNA = "person.anna"
NIGHT = "2026-11-02 23:00:00+01:00"
MORNING = "2026-11-03 07:00:01+01:00"


@pytest.fixture
async def phone(
    hass: HomeAssistant, mobile_app_device: AddDevice, freezer: FrozenDateTimeFactory
) -> FakeDevice:
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-11-02 21:00:00+01:00")
    set_person(hass, ANNA, "home", user_id="anna-id")
    return await mobile_app_device("Anna's phone", user_id="anna-id", person_entity_id=ANNA)


async def quiet_hours(hass: HomeAssistant, entry: MockConfigEntry, action: str) -> None:
    await add_policy(hass, entry, "Night", **{**QUIET, "action": action})


async def notify(hass: HomeAssistant, entry: MockConfigEntry, message: str, **data: Any) -> None:
    await hass.services.async_call(
        DOMAIN,
        "notify",
        {
            "id": "m",
            "message": message,
            "severity": "warning",
            "channels": ["push", "persistent"],
            "to": {"push": {"recipients": [ANNA]}},
            "dismiss": "user",
            **data,
        },
        blocking=True,
    )
    await settle(hass, entry)


async def clear(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await hass.services.async_call(DOMAIN, "clear_notifications", {"id": "m"}, blocking=True)
    await settle(hass, entry)


def taken_back(phone: FakeDevice) -> int:
    return sum(c.data["message"] == "clear_notification" for c in phone.calls)


def sent(phone: FakeDevice) -> list[str]:
    return [c.data["message"] for c in pushes(phone)]


@pytest.mark.parametrize("action", ["wait", "drop"])
@pytest.mark.parametrize("updates", [1, 2])
async def test_a_clear_after_a_quiet_update_takes_the_earlier_delivery_back(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
    action: str,
    updates: int,
) -> None:
    await quiet_hours(hass, entry, action)
    await notify(hass, entry, "Leak")
    freezer.move_to(NIGHT)
    for number in range(updates):
        await notify(hass, entry, f"Leak at night {number}")
    await clear(hass, entry)
    assert sent(phone) == ["Leak"]
    assert taken_back(phone) == 1
    assert len(persistent_capture.dismiss) == 1


async def test_a_clear_after_a_restart_takes_the_earlier_push_back(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
) -> None:
    await quiet_hours(hass, entry, "wait")
    await notify(hass, entry, "Leak")
    freezer.move_to(NIGHT)
    await notify(hass, entry, "Leak at night")
    await restart(hass, entry)
    await settle(hass, entry)
    await clear(hass, entry)
    assert sent(phone) == ["Leak"]
    assert taken_back(phone) == 1


async def test_a_released_update_replaces_the_push_and_one_clear_takes_it_back(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
) -> None:
    await quiet_hours(hass, entry, "wait")
    await notify(hass, entry, "Leak")
    freezer.move_to(NIGHT)
    await notify(hass, entry, "Leak at night")
    freezer.move_to(MORNING)
    await wait(hass, entry, freezer, 0.1)
    assert sent(phone) == ["Leak", "Leak at night"]
    await clear(hass, entry)
    assert taken_back(phone) == 1


async def test_a_dismissal_takes_the_earlier_push_back_and_drops_the_held_update(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
) -> None:
    await quiet_hours(hass, entry, "wait")
    await notify(hass, entry, "Leak")
    freezer.move_to(NIGHT)
    await notify(hass, entry, "Leak at night")
    entry.runtime_data.dismiss("m", "anna-id")
    await settle(hass, entry)
    assert taken_back(phone) == 1
    freezer.move_to(MORNING)
    await wait(hass, entry, freezer, 0.1)
    assert sent(phone) == ["Leak"]
    await clear(hass, entry)
    assert taken_back(phone) == 1  # taken back once


@pytest.mark.parametrize(
    ("action", "at"),
    [
        ("wait", "2026-11-02 23:00:00+01:00"),  # the snooze ends before the held update is due
        ("wait", "2026-11-03 06:50:00+01:00"),  # the held update is due during the snooze
        ("drop", "2026-11-03 06:50:00+01:00"),
    ],
)
async def test_a_snooze_takes_the_earlier_push_back_and_the_message_comes_again(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
    action: str,
    at: str,
) -> None:
    await quiet_hours(hass, entry, action)
    await notify(hass, entry, "Leak")
    freezer.move_to(at)
    await notify(hass, entry, "Leak at night", snooze="user")
    seconds = entry.runtime_data.quick_snooze_seconds
    entry.runtime_data.snooze("m", "anna-id", seconds)
    await settle(hass, entry)
    assert taken_back(phone) == 1
    await wait(hass, entry, freezer, 10.1)  # from 06:50 this passes the end of quiet hours
    assert sent(phone) == ["Leak"]  # nothing during the snooze
    await wait(hass, entry, freezer, seconds / 60)
    freezer.move_to(MORNING if "23:00" in at else "2026-11-03 09:00:00+01:00")
    await wait(hass, entry, freezer, 0.1)
    assert sent(phone) == ["Leak", "Leak at night"]


async def test_a_button_of_the_earlier_push_still_works(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
) -> None:
    await quiet_hours(hass, entry, "drop")
    await notify(hass, entry, "Leak")
    freezer.move_to(NIGHT)
    await notify(hass, entry, "Leak at night")
    await fire_app_action(hass, "hu:m:person.anna:dismiss", user_id="anna-id")
    await settle(hass, entry)
    assert entry.runtime_data.banners["m"].dismissed_by == ["anna-id"]
    assert taken_back(phone) == 1


async def test_a_clear_after_a_failed_update_takes_the_earlier_push_back(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    persistent_capture: PersistentCapture,
) -> None:
    await notify(hass, entry, "Leak")
    cleared: list[ServiceCall] = []

    async def offline(call: ServiceCall) -> None:
        if call.data["message"] != "clear_notification":
            raise HomeAssistantError("offline")
        cleared.append(call)

    hass.services.async_register("notify", phone.notify_service, offline)
    await notify(hass, entry, "Leak, now worse")
    await clear(hass, entry)
    assert len(cleared) == 1


async def test_a_clear_takes_nothing_back_from_someone_who_never_got_it(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
) -> None:
    await quiet_hours(hass, entry, "wait")
    freezer.move_to(NIGHT)
    await notify(hass, entry, "Leak")
    await notify(hass, entry, "Leak, now worse")
    await clear(hass, entry)
    assert not phone.calls
    assert not persistent_capture.dismiss


async def test_a_watch_rule_that_ends_takes_back_the_push_of_before_quiet_hours(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    phone: FakeDevice,
    freezer: FrozenDateTimeFactory,
) -> None:
    await quiet_hours(hass, entry, "drop")
    await add_policy(
        hass,
        entry,
        "Tell",
        type="deliver",
        channels=["push"],
        targets={"push": {"recipients": [ANNA]}},
    )
    await set_state(hass, "on", level=0)
    data: dict[str, Any] = {
        "message": "Window open {{ state_attr('binary_sensor.window', 'level') }}"
    }
    add_rule(hass, entry, **data)
    await settle(hass, entry)
    freezer.move_to(NIGHT)
    await set_state(hass, "on", level=1)
    await settle(hass, entry)
    await set_state(hass, "off")
    await settle(hass, entry)
    assert sent(phone) == ["Window open 0"]
    assert taken_back(phone) == 1
