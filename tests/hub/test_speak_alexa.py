"""Alexa Devices players speak through the notify entities of their device (N-136, N-137)."""

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.heads_up.const import DOMAIN
from custom_components.heads_up.hub.channels.speak import needs_tts_engine

from .helpers import FakeSpeakers, settle, tick

PLAYER = "media_player.echo"
ANNOUNCE = "notify.echo_announce"
SPEAK = "notify.echo_speak"


def add_echo(hass: HomeAssistant, *keys: str) -> None:
    """An Echo as the alexa_devices integration registers it: no announce feature, and notify
    entities on the same device."""
    alexa = MockConfigEntry(domain="alexa_devices")
    alexa.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=alexa.entry_id, identifiers={("alexa_devices", "G0")}
    )
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "media_player",
        "alexa_devices",
        "G0-media",
        device_id=device.id,
        suggested_object_id="echo",
    )
    hass.states.async_set(PLAYER, "idle", {"supported_features": 4 | 512, "volume_level": 0.2})
    for key in keys:
        entry = registry.async_get_or_create(
            "notify",
            "alexa_devices",
            f"G0-{key}",
            device_id=device.id,
            translation_key=key,
            suggested_object_id=f"echo_{key}",
        )
        hass.states.async_set(entry.entity_id, "unknown")


@pytest.fixture
def notify_calls(hass: HomeAssistant) -> list[ServiceCall]:
    return async_mock_service(hass, "notify", "send_message")


async def say(hass: HomeAssistant, entry: MockConfigEntry, **data: Any) -> dict[str, Any]:
    body = {
        "id": "m",
        "message": "Water leak",
        "channels": ["speak"],
        "to": {"speak": {"recipients": [PLAYER]}},
        **data,
    }
    result = await hass.services.async_call(
        DOMAIN, "notify", body, blocking=True, return_response=True
    )
    await settle(hass, entry)
    assert result is not None
    return dict(result)


async def test_the_announce_entity_says_it(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    fake_speakers: FakeSpeakers,
    notify_calls: list[ServiceCall],
) -> None:
    add_echo(hass, "speak", "announce")
    result = await say(hass, entry)
    assert result["channels"]["speak"]["sent"] == 1
    (call,) = notify_calls
    assert call.data == {"entity_id": ANNOUNCE, "message": "Water leak"}
    assert not fake_speakers.play_media and not fake_speakers.tts_speak


async def test_no_text_to_speech_engine_is_needed(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    fake_speakers: FakeSpeakers,
    notify_calls: list[ServiceCall],
) -> None:
    hass.states.async_remove(fake_speakers.tts_entity)
    add_echo(hass, "announce")
    await say(hass, entry)
    assert len(notify_calls) == 1


@pytest.mark.parametrize("announce", ["missing", "unavailable"])
async def test_the_speak_entity_is_the_second_choice(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    fake_speakers: FakeSpeakers,
    notify_calls: list[ServiceCall],
    announce: str,
) -> None:
    add_echo(hass, "speak", *(["announce"] if announce == "unavailable" else []))
    if announce == "unavailable":
        hass.states.async_set(ANNOUNCE, "unavailable")
    await say(hass, entry)
    (call,) = notify_calls
    assert call.data["entity_id"] == SPEAK


async def test_without_a_notify_entity_the_delivery_fails(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    fake_speakers: FakeSpeakers,
    notify_calls: list[ServiceCall],
) -> None:
    add_echo(hass)
    await say(hass, entry)  # the answer is the plan; the trace has the outcome
    assert entry.runtime_data.hub.trace.entries("m")[-1]["reason"] == "no_announce_entity"
    assert not notify_calls and not fake_speakers.play_media


async def test_the_volume_is_set_and_put_back(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    fake_speakers: FakeSpeakers,
    notify_calls: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    add_echo(hass, "announce")
    await say(hass, entry, volume=0.6)
    assert [c.data["volume_level"] for c in fake_speakers.volume_set] == [0.6]
    hass.states.async_set(PLAYER, "idle", {"supported_features": 4 | 512, "volume_level": 0.6})
    await tick(hass, freezer, 61)
    assert [c.data["volume_level"] for c in fake_speakers.volume_set] == [0.6, 0.2]


async def test_an_alexa_player_does_not_ask_for_an_engine(
    hass: HomeAssistant, fake_speakers: FakeSpeakers
) -> None:
    """The panel warns about a missing engine only for players that need one."""
    add_echo(hass, "announce")
    assert not needs_tts_engine(hass, PLAYER)
    assert not needs_tts_engine(hass, fake_speakers.satellite)
    assert needs_tts_engine(hass, fake_speakers.plain_player)
