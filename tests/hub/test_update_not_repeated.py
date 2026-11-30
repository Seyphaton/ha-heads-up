"""Mail, speech and custom channels are not repeated by updates of a message, and an update
that shows a message delivers it once (D-166, D-301, D-310, D-311)."""

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant, ServiceCall
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.heads_up.const import DOMAIN
from custom_components.heads_up.hub.channels import speak

from ..test_restart import restart
from ..test_rules import add_rule, rule_id, set_state
from .conftest import AddDevice
from .helpers import FakeSpeakers, PersistentCapture, set_person, settle
from .policy_support import (
    FALLBACK,
    QUIET,
    REMINDER,
    SUMMARIZE,
    add_policy,
    make_household,
    pushes,
    summaries,
    wait,
)
from .test_custom_channels import add_channel

ANNA = "person.anna"
CHAT = "custom_chat"  # a custom channel with a value per person
BEN = "person.ben"
SENSOR = "binary_sensor.leak"
OTHER = "binary_sensor.other"
REASONS = {"mail": "already_sent", "speak": "already_spoken", CHAT: "already_sent"}


@pytest.fixture(autouse=True)
def fake_media_source(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(speak, "media_source_id", lambda hass, text, engine, lang: f"tts://{text}")


@pytest.fixture
def mailbox(hass: HomeAssistant, entry: MockConfigEntry) -> list[ServiceCall]:
    entry.runtime_data.options["mail_service"] = "smtp_house"
    set_person(hass, ANNA, "home", user_id="anna-id")
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data={
                "person": ANNA,
                "channels": ["banner", "push", "popup", "mail", "inbox"],
                "mail_address": "anna@example.com",
            },
            subentry_type="recipient_profile",
            title=ANNA,
            unique_id=None,
        ),
    )
    return async_mock_service(hass, "notify", "smtp_house")


@pytest.fixture
async def chat(
    hass: HomeAssistant, entry: MockConfigEntry, mailbox: list[ServiceCall]
) -> list[ServiceCall]:
    """Anna also takes the custom channel."""
    calls = async_mock_service(hass, "notify", "family")
    await add_channel(hass, entry, CHAT, target_mode="person_value", service="family")
    profile = next(s for s in entry.subentries.values() if s.subentry_type == "recipient_profile")
    hass.config_entries.async_update_subentry(
        entry,
        profile,
        data={
            **profile.data,
            "channels": ["banner", "mail", CHAT],
            "custom_targets": {CHAT: {"values": ["111"]}},
        },
    )
    await hass.async_block_till_done()
    return calls


@pytest.fixture(params=["mail", "speak", CHAT])
def case(
    request: pytest.FixtureRequest,
    mailbox: list[ServiceCall],
    fake_speakers: FakeSpeakers,
    chat: list[ServiceCall],
) -> tuple[str, str, list[ServiceCall]]:
    """The channel, its recipient and the calls it makes."""
    if request.param == CHAT:
        return CHAT, ANNA, chat
    if request.param == "mail":
        return "mail", ANNA, mailbox
    return "speak", fake_speakers.satellite, fake_speakers.announce


async def notify(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    channel: str,
    recipient: str,
    message: str,
    **data: Any,
) -> dict[str, Any]:
    result = await hass.services.async_call(
        DOMAIN,
        "notify",
        {
            "id": "m",
            "message": message,
            "severity": "warning",
            "channels": [channel],
            "to": {channel: {"recipients": [recipient]}},
            **data,
        },
        blocking=True,
        return_response=True,
    )
    await settle(hass, entry)
    assert result is not None
    return dict(result)


def state_of(entry: MockConfigEntry, message_id: str, channel: str, recipient: str) -> str:
    return str(entry.runtime_data.hub.ledger.rows[(message_id, channel, recipient)].state)


async def test_no_update_sends_again(
    hass: HomeAssistant, entry: MockConfigEntry, case: tuple[str, str, list[ServiceCall]]
) -> None:
    channel, recipient, calls = case
    await notify(hass, entry, channel, recipient, "Leak 0")
    for number in range(1, 5):
        result = await notify(hass, entry, channel, recipient, f"Leak {number}")
        assert result["channels"][channel] == {"sent": 0, "held": 0, "skipped": 1, "failed": 0}
        assert [r["reason"] for r in result["reasons"]] == [REASONS[channel]]
    assert len(calls) == 1
    assert state_of(entry, "m", channel, recipient) == "sent"
    assert entry.runtime_data.hub.delivered("m") == {(channel, recipient)}
    traced = [e["reason"] for e in entry.runtime_data.hub.trace.entries("m")]
    assert traced.count(REASONS[channel]) == 4  # every update stays visible in the Message Log


async def test_an_identical_update_does_not_make_the_next_one_send(
    hass: HomeAssistant, entry: MockConfigEntry, case: tuple[str, str, list[ServiceCall]]
) -> None:
    channel, recipient, calls = case
    for message in ("Leak", "Leak", "Leak", "Worse", "Worse still"):
        await notify(hass, entry, channel, recipient, message)
    assert len(calls) == 1


async def test_a_clear_after_updates_ends_the_message_and_sends_nothing(
    hass: HomeAssistant, entry: MockConfigEntry, case: tuple[str, str, list[ServiceCall]]
) -> None:
    channel, recipient, calls = case
    for number in range(3):
        await notify(hass, entry, channel, recipient, f"Leak {number}")
    await hass.services.async_call(DOMAIN, "clear_notifications", {"id": "m"}, blocking=True)
    await settle(hass, entry)
    hub = entry.runtime_data.hub
    assert len(calls) == 1
    assert hub.delivered("m") == frozenset()
    assert not hub.ledger.for_message("m")
    assert [e["result"] for e in hub.trace.entries("m")].count("cleared") == 1
    await notify(hass, entry, channel, recipient, "Leak again")  # a new message is sent
    assert len(calls) == 2


@pytest.mark.parametrize("action", ["wait", "drop", "quiet"])
async def test_an_update_in_quiet_hours_does_not_make_a_later_one_send(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    case: tuple[str, str, list[ServiceCall]],
    freezer: FrozenDateTimeFactory,
    action: str,
) -> None:
    channel, recipient, calls = case
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-11-02 21:00:00+01:00")
    await add_policy(hass, entry, "Night", **{**QUIET, "action": action})
    await notify(hass, entry, channel, recipient, "Leak")
    freezer.move_to("2026-11-02 23:00:00+01:00")
    await notify(hass, entry, channel, recipient, "Leak at night")
    freezer.move_to("2026-11-03 08:00:00+01:00")
    await wait(hass, entry, freezer, 1)
    await notify(hass, entry, channel, recipient, "Leak in the morning")
    assert len(calls) == 1


@pytest.mark.parametrize(("action", "calls_after"), [("drop", 1), ("wait", 2)])
async def test_an_update_after_a_quiet_escalation_does_not_send_again(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    case: tuple[str, str, list[ServiceCall]],
    freezer: FrozenDateTimeFactory,
    action: str,
    calls_after: int,
) -> None:
    channel, recipient, calls = case
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-11-02 21:58:00+01:00")
    await add_policy(hass, entry, "Night", **{**QUIET, "action": action})
    await add_policy(
        hass,
        entry,
        "Later",
        type="escalation",
        after_minutes=5,
        channels=[channel],
        targets={channel: {"recipients": [recipient]}},
    )
    await notify(hass, entry, channel, recipient, "Leak")
    await wait(hass, entry, freezer, 5.1)  # quiet hours catch the escalation
    result = await notify(hass, entry, channel, recipient, "Leak, now worse")
    assert [r["reason"] for r in result["reasons"]] == [REASONS[channel]]
    freezer.move_to("2026-11-03 07:00:01+01:00")
    await wait(hass, entry, freezer, 0.1)
    await notify(hass, entry, channel, recipient, "Leak, still there")
    assert len(calls) == calls_after  # a held escalation is still sent, an update never


async def test_a_reminder_still_repeats_after_an_update(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    case: tuple[str, str, list[ServiceCall]],
    freezer: FrozenDateTimeFactory,
) -> None:
    channel, recipient, calls = case
    await add_policy(hass, entry, "Again", **REMINDER)
    await notify(hass, entry, channel, recipient, "Leak")
    await notify(hass, entry, channel, recipient, "Leak, now worse")
    await wait(hass, entry, freezer, 10.1)
    assert len(calls) == 2


async def test_a_watch_rule_message_does_not_send_again_through_a_deliver_policy(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    fake_speakers: FakeSpeakers,
    freezer: FrozenDateTimeFactory,
) -> None:
    await add_policy(
        hass,
        entry,
        "Tell",
        type="deliver",
        channels=["mail", "speak"],
        targets={
            "mail": {"recipients": [ANNA]},
            "speak": {"recipients": [fake_speakers.satellite]},
        },
    )
    await add_policy(hass, entry, "Again", **REMINDER)
    await set_state(hass, "on", level=0)
    message = "Window open {{ state_attr('binary_sensor.window', 'level') }}"
    sub = add_rule(hass, entry, message=message)
    await settle(hass, entry)
    for level in range(1, 5):
        await set_state(hass, "on", level=level)
        await settle(hass, entry)
    assert entry.runtime_data.rules[rule_id(sub)].message == "Window open 4"
    assert len(mailbox) == 1 and len(fake_speakers.announce) == 1
    assert state_of(entry, rule_id(sub), "mail", ANNA) == "sent"
    assert state_of(entry, rule_id(sub), "speak", fake_speakers.satellite) == "sent"
    await wait(hass, entry, freezer, 10.1)  # the reminder still has something to repeat
    assert len(mailbox) == 2 and len(fake_speakers.announce) == 2


# After a dismissal or a snooze (D-311) ------------------------------------------------------

CHOICES: dict[str, Any] = {"dismiss": "user", "snooze": "user"}


async def mail(hass: HomeAssistant, entry: MockConfigEntry, message: str) -> dict[str, Any]:
    return await notify(hass, entry, "mail", ANNA, message, **CHOICES)


async def dismiss(hass: HomeAssistant, entry: MockConfigEntry, message_id: str = "m") -> None:
    entry.runtime_data.dismiss(message_id, "anna-id")
    await settle(hass, entry)


async def snooze(hass: HomeAssistant, entry: MockConfigEntry) -> int:
    seconds = int(entry.runtime_data.quick_snooze_seconds)
    entry.runtime_data.snooze("m", "anna-id", seconds)
    await settle(hass, entry)
    return seconds


@pytest.mark.parametrize("take_back", [dismiss, snooze])
async def test_an_update_after_a_dismissal_or_during_a_snooze_does_not_mail_again(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
    take_back: Any,
) -> None:
    await mail(hass, entry, "Leak")
    await take_back(hass, entry)
    assert state_of(entry, "m", "mail", ANNA) == "cleared"
    assert entry.runtime_data.hub.delivered("m") == {("mail", ANNA)}
    result = await mail(hass, entry, "Leak, now worse")
    assert result["channels"]["mail"] == {"sent": 0, "held": 0, "skipped": 1, "failed": 0}
    assert [r["reason"] for r in result["reasons"]] == ["already_sent"]
    assert state_of(entry, "m", "mail", ANNA) == "sent"  # shown again: they have it
    await mail(hass, entry, "Leak, worse still")
    await wait(hass, entry, freezer, 60)  # the update ended the snooze
    assert len(mailbox) == 1


async def test_a_dismissal_does_not_make_an_update_forget_a_mail_behind_a_held_escalation(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-11-02 21:58:00+01:00")
    await add_policy(hass, entry, "Night", **{**QUIET, "action": "wait"})
    await add_policy(
        hass,
        entry,
        "Later",
        type="escalation",
        after_minutes=5,
        channels=["mail"],
        targets={"mail": {"recipients": [ANNA]}},
    )
    await mail(hass, entry, "Leak")
    await wait(hass, entry, freezer, 5.1)
    await dismiss(hass, entry)
    await mail(hass, entry, "Leak, now worse")
    assert len(mailbox) == 1


async def test_the_mail_after_a_snooze_still_goes_out_after_an_update(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await mail(hass, entry, "Leak")
    await snooze(hass, entry)
    await mail(hass, entry, "Leak, now worse")
    seconds = await snooze(hass, entry)
    assert len(mailbox) == 1
    await wait(hass, entry, freezer, seconds / 60 + 0.1)
    assert [c.data["message"] for c in mailbox] == ["Leak", "Leak, now worse"]


async def test_a_reminder_includes_the_person_again_after_a_dismissal_and_an_update(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await add_policy(hass, entry, "Again", **REMINDER)
    await mail(hass, entry, "Leak")
    await dismiss(hass, entry)
    await mail(hass, entry, "Leak, now worse")
    await wait(hass, entry, freezer, 10.1)
    assert len(mailbox) == 2


async def test_an_escalation_still_mails_again_after_a_dismissal_and_an_update(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await add_policy(
        hass,
        entry,
        "Later",
        type="escalation",
        after_minutes=5,
        channels=["mail"],
        targets={"mail": {"recipients": [ANNA]}},
    )
    await mail(hass, entry, "Leak")
    await dismiss(hass, entry)
    await mail(hass, entry, "Leak, now worse")
    await wait(hass, entry, freezer, 5.1)
    assert len(mailbox) == 2


async def test_a_watch_rule_message_does_not_mail_again_after_a_dismissal_and_a_change(
    hass: HomeAssistant, entry: MockConfigEntry, mailbox: list[ServiceCall]
) -> None:
    await add_policy(
        hass,
        entry,
        "Tell",
        type="deliver",
        channels=["mail"],
        targets={"mail": {"recipients": [ANNA]}},
    )
    await set_state(hass, "on", level=0)
    message = "Window open {{ state_attr('binary_sensor.window', 'level') }}"
    sub = add_rule(hass, entry, message=message, dismissible=True)
    await settle(hass, entry)
    await dismiss(hass, entry, rule_id(sub))
    await set_state(hass, "on", level=1)
    await settle(hass, entry)
    assert len(mailbox) == 1
    assert state_of(entry, rule_id(sub), "mail", ANNA) == "cleared"  # still dismissed


# An update that shows a message (D-311) -----------------------------------------------------


def condition(entity: str, **data: Any) -> dict[str, Any]:
    return {"condition": {"entity_id": entity, "state": "on", **data}}


async def test_an_update_that_shows_a_waiting_message_delivers_once_on_every_channel(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    mobile_app_device: AddDevice,
    fake_speakers: FakeSpeakers,
    persistent_capture: PersistentCapture,
) -> None:
    phone = await mobile_app_device("Anna's phone", user_id="anna-id", person_entity_id=ANNA)
    people = ["push", "popup", "mail", "inbox"]
    channels = ["banner", *people, "speak", "persistent"]
    targets = {c: {"recipients": [ANNA]} for c in people}
    targets["speak"] = {"recipients": [fake_speakers.satellite]}
    hass.states.async_set(SENSOR, "off")
    hass.states.async_set(OTHER, "on")
    for message, entity in (("Old", SENSOR), ("New", OTHER)):
        await hass.services.async_call(
            DOMAIN,
            "notify",
            {"id": "m", "message": message, "channels": channels, "to": targets}
            | condition(entity),
            blocking=True,
        )
        await settle(hass, entry)
    assert len(mailbox) == 1 and len(pushes(phone)) == 1
    assert len(fake_speakers.announce) == 1 and len(persistent_capture.create) == 1
    sent = [
        e["channel"] for e in entry.runtime_data.hub.trace.entries("m") if e["result"] == "sent"
    ]
    assert sorted(sent) == sorted(channels)
    rows = entry.runtime_data.hub.ledger.for_message("m")
    assert {str(r.state) for r in rows} == {"sent"}


async def test_a_new_wait_after_an_update_does_not_mail_or_say_it_again(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    case: tuple[str, str, list[ServiceCall]],
    freezer: FrozenDateTimeFactory,
) -> None:
    channel, recipient, calls = case
    hass.states.async_set(SENSOR, "on")
    waiting = condition(SENSOR, **{"for": 60})
    await notify(hass, entry, channel, recipient, "Leak", **waiting)
    await wait(hass, entry, freezer, 1.1)
    result = await notify(hass, entry, channel, recipient, "Leak, now worse", **waiting)
    assert result["status"] == "waiting"
    assert [r["reason"] for r in result["reasons"]] == [REASONS[channel]]
    await wait(hass, entry, freezer, 1.1)
    assert entry.runtime_data.banners["m"].active
    assert len(calls) == 1
    assert state_of(entry, "m", channel, recipient) == "sent"


async def test_a_new_wait_does_not_start_a_fallback_for_what_was_mailed_before(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    mobile_app_device: AddDevice,
    freezer: FrozenDateTimeFactory,
) -> None:
    set_person(hass, BEN, "home", user_id="ben-id")
    ben = await mobile_app_device("Ben's phone", user_id="ben-id", person_entity_id=BEN)
    await add_policy(hass, entry, "Else", **FALLBACK)
    hass.states.async_set(SENSOR, "on")
    waiting = condition(SENSOR, **{"for": 60})
    for message in ("Leak", "Leak, now worse"):
        await notify(hass, entry, "mail", ANNA, message, **waiting)
        await wait(hass, entry, freezer, 1.1)
    assert len(mailbox) == 1 and not pushes(ben)


async def test_a_new_wait_replaces_what_a_deliver_policy_sent(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    freezer: FrozenDateTimeFactory,
) -> None:
    home = await make_household(hass, mobile_app_device)
    await add_policy(
        hass,
        entry,
        "Also Ben",
        type="deliver",
        channels=["push"],
        targets={"push": {"recipients": [BEN]}},
    )
    hass.states.async_set(SENSOR, "on")
    waiting = condition(SENSOR, **{"for": 60})
    for message in ("Leak", "Leak, now worse"):
        await notify(hass, entry, "push", ANNA, message, **waiting)
        await wait(hass, entry, freezer, 1.1)
    assert [c.data["message"] for c in pushes(home.ben)] == ["Leak", "Leak, now worse"]


@pytest.mark.parametrize("channel", ["mail", "speak"])
async def test_a_condition_that_turns_false_and_true_again_still_sends_again(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    fake_speakers: FakeSpeakers,
    freezer: FrozenDateTimeFactory,
    channel: str,
) -> None:
    recipient = ANNA if channel == "mail" else fake_speakers.satellite
    calls = mailbox if channel == "mail" else fake_speakers.announce
    hass.states.async_set(SENSOR, "on")
    await notify(hass, entry, channel, recipient, "Leak", mode="recurring", **condition(SENSOR))
    for state in ("off", "on"):
        hass.states.async_set(SENSOR, state)
        await wait(hass, entry, freezer, 2)
    assert len(calls) == 2


async def test_a_held_message_that_an_update_shows_is_summarized_with_the_new_text(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mailbox: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await add_policy(hass, entry, "Digest", **SUMMARIZE)
    hass.states.async_set(SENSOR, "off")
    hass.states.async_set(OTHER, "on")
    await notify(hass, entry, "mail", ANNA, "Old text", **condition(SENSOR))
    await notify(hass, entry, "mail", ANNA, "New text", **condition(OTHER))
    assert not mailbox
    await wait(hass, entry, freezer, 61)
    (summary,) = summaries(entry)
    assert "New text" in summary.message and "Old text" not in summary.message
    assert len(mailbox) == 1


# A wait takes nothing back, and forgets nothing (D-312) -------------------------------------


async def shown_then_waiting(
    hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """A message on push and the bell that was shown, then updated and waits again."""
    hass.states.async_set(SENSOR, "on")
    for message in ("Leak", "Leak, now worse"):
        await hass.services.async_call(
            DOMAIN,
            "notify",
            {
                "id": "m",
                "message": message,
                "channels": ["push", "persistent"],
                "to": {"push": {"recipients": [ANNA]}},
                "dismiss": "user",
            }
            | condition(SENSOR, **{"for": 60}),
            blocking=True,
        )
        await settle(hass, entry)
        if message == "Leak":
            await wait(hass, entry, freezer, 1.1)
    assert not entry.runtime_data.banners["m"].active


def taken_back(phone: Any) -> int:
    return sum(c.data["message"] == "clear_notification" for c in phone.calls)


async def clear(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await hass.services.async_call(DOMAIN, "clear_notifications", {"id": "m"}, blocking=True)
    await settle(hass, entry)


@pytest.mark.parametrize("restarted", [False, True])
async def test_a_clear_during_a_new_wait_takes_back_what_was_delivered(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
    restarted: bool,
) -> None:
    set_person(hass, ANNA, "home", user_id="anna-id")
    phone = await mobile_app_device("Anna's phone", user_id="anna-id", person_entity_id=ANNA)
    await shown_then_waiting(hass, entry, freezer)
    if restarted:
        await restart(hass, entry)
        await settle(hass, entry)
    dismissed = len(persistent_capture.dismiss)
    await clear(hass, entry)
    assert taken_back(phone) == 1
    assert len(persistent_capture.dismiss) == dismissed + 1


async def test_a_dismissal_during_a_new_wait_takes_the_push_back(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    persistent_capture: PersistentCapture,
    freezer: FrozenDateTimeFactory,
) -> None:
    set_person(hass, ANNA, "home", user_id="anna-id")
    phone = await mobile_app_device("Anna's phone", user_id="anna-id", person_entity_id=ANNA)
    await shown_then_waiting(hass, entry, freezer)
    await dismiss(hass, entry)
    assert taken_back(phone) == 1


async def test_a_restart_during_a_wait_still_delivers_the_update_once(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    set_person(hass, ANNA, "home", user_id="anna-id")
    phone = await mobile_app_device("Anna's phone", user_id="anna-id", person_entity_id=ANNA)
    hass.states.async_set(SENSOR, "on")
    hass.states.async_set(OTHER, "off")
    await notify(hass, entry, "push", ANNA, "Leak", **condition(SENSOR))
    await notify(hass, entry, "push", ANNA, "Leak, now worse", **condition(OTHER))
    assert await hass.config_entries.async_unload(entry.entry_id)
    hass.states.async_set(OTHER, "on")  # turns true while Heads Up is not loaded
    assert await hass.config_entries.async_setup(entry.entry_id)
    await settle(hass, entry)
    await restart(hass, entry)  # and nothing is sent a second time
    await settle(hass, entry)
    assert [c.data["message"] for c in pushes(phone)] == ["Leak", "Leak, now worse"]
