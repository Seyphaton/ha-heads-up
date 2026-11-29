"""Mail, speech and custom channels are not repeated by any number of updates of a message
(D-166, D-301, D-310)."""

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant, ServiceCall
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.heads_up.const import DOMAIN
from custom_components.heads_up.hub.channels import speak

from ..test_rules import add_rule, rule_id, set_state
from .helpers import FakeSpeakers, set_person, settle
from .policy_support import QUIET, REMINDER, add_policy, wait
from .test_custom_channels import add_channel

ANNA = "person.anna"
CHAT = "custom_chat"  # a custom channel with a value per person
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
                "channels": ["banner", "mail"],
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
    hass: HomeAssistant, entry: MockConfigEntry, channel: str, recipient: str, message: str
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
