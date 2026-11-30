"""Shared screens and fixed locations (D-316): audiences, occupancy, delivery rules, the form."""

from typing import Any

import pytest
from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

from custom_components.heads_up.hub.channels import speak
from custom_components.heads_up.hub.panel_config import editors
from custom_components.heads_up.hub.panel_data import _dismissed_by_all

from .conftest import AddDevice
from .helpers import FakeSpeakers, set_person, settle
from .policy_support import (
    FALLBACK,
    Household,
    add_audience,
    add_policy,
    make_household,
    move,
    pushes,
    send,
)
from .test_rule_audience import WINDOW, add_rule

SCREEN = "person.screen"
FAILED_EVENT = "heads_up_delivery_failed"


@pytest.fixture
def options() -> dict[str, Any]:
    return {"presence_debounce_seconds": 0, "policy_mode": "all"}


@pytest.fixture(autouse=True)
def fake_media_source(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(speak, "media_source_id", lambda hass, text, engine, lang: f"tts://{text}")


async def add_profile(
    hass: HomeAssistant, entry: MockConfigEntry, person: str, **data: Any
) -> ConfigSubentry:
    subentry = ConfigSubentry(
        data={"person": person, "channels_v": 2, **data},
        subentry_type="recipient_profile",
        title=person,
        unique_id=None,
    )
    hass.config_entries.async_add_subentry(entry, subentry)
    await hass.async_block_till_done()
    return subentry


async def add_screen(hass: HomeAssistant, entry: MockConfigEntry, **data: Any) -> ConfigSubentry:
    """A person with a Home Assistant user and no tracker, marked as a shared screen."""
    set_person(hass, SCREEN, None, user_id="screen-id")
    await hass.async_block_till_done()
    return await add_profile(hass, entry, SCREEN, shared_screen=True, **data)


async def members(entry: MockConfigEntry, name: str, severity: str = "warning") -> list[str]:
    resolver = entry.runtime_data.hub.resolver
    result = await resolver.members(resolver.audience(name), severity)
    return sorted(m.key for m in result.recipients)


def popups(entry: MockConfigEntry, user: str) -> list[str]:
    channel = entry.runtime_data.hub.channels.get("popup")
    return [m["id"] for m in channel.messages_for(user)]


async def home(hass: HomeAssistant, mobile_app_device: AddDevice) -> Household:
    return await make_household(hass, mobile_app_device)


# Where a recipient is ------------------------------------------------------------------------


@pytest.mark.parametrize("severity", ["warning", "critical"])
async def test_a_screen_is_at_home_and_never_not_home(
    hass: HomeAssistant, entry: MockConfigEntry, severity: str
) -> None:
    await add_screen(hass, entry)
    assert await members(entry, "At home", severity) == [SCREEN]
    assert await members(entry, "Not home", severity) == []
    assert await members(entry, "Everyone", severity) == [SCREEN]


async def test_a_screen_stands_in_the_zone_chosen_for_it(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry, screen_zone="zone.work")
    await add_audience(
        hass, entry, "At work", kind="presence", presence="in_zone", zone="zone.work"
    )
    await add_audience(
        hass, entry, "Not at work", kind="presence", presence="not_in_zone", zone="zone.work"
    )
    assert await members(entry, "At work") == [SCREEN]
    assert await members(entry, "Not at work") == []
    assert await members(entry, "At home") == []


async def test_a_person_can_be_always_or_never_in_a_zone(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, "person.anna", None)
    set_person(hass, "person.ben", "home")
    await add_profile(
        hass, entry, "person.anna", home_entity="always", zone_entities={"zone.work": "never"}
    )
    await add_profile(hass, entry, "person.ben", home_entity="never")
    await add_audience(
        hass, entry, "Not at work", kind="presence", presence="not_in_zone", zone="zone.work"
    )
    assert await members(entry, "At home") == ["person.anna"]
    assert await members(entry, "Not home") == ["person.ben"]
    assert "person.anna" in await members(entry, "Not at work")


async def test_the_reason_of_a_fixed_member_says_so(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    resolver = entry.runtime_data.hub.resolver
    result = await resolver.members(resolver.audience("At home"), "warning")
    assert [m.reason for m in result.recipients] == ["fixed_place"]


# Both banner sources (rule 9) --------------------------------------------------------------


async def test_a_banner_from_an_action_for_at_home_includes_the_screen(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    at_home = "binary_sensor.heads_up_audience_at_home"
    await send(hass, entry, channels=["banner"], to={"banner": {"audience": at_home}})
    assert entry.runtime_data.banners["m"].people == [SCREEN]


async def test_a_banner_from_a_watch_rule_for_at_home_includes_the_screen(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    hass.states.async_set(WINDOW, "on")
    await add_rule(hass, entry, audience="at_home")
    await settle(hass, entry)
    (banner,) = entry.runtime_data.rules.values()
    assert banner.people == [SCREEN]


# Who counts as somebody ----------------------------------------------------------------------


async def test_a_screen_never_keeps_the_house_occupied(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, "person.anna", "home")
    await add_screen(hass, entry)
    resolver = entry.runtime_data.hub.resolver
    assert resolver.presence.home == {"person.anna"}
    assert resolver.persons_at_home() == ["person.anna"]
    set_person(hass, "person.anna", "not_home")
    await hass.async_block_till_done()
    assert await members(entry, "Last to leave") == ["person.anna"]
    assert await members(entry, "First home") == []
    set_person(hass, "person.anna", "home")
    await hass.async_block_till_done()
    assert await members(entry, "First home") == ["person.anna"]


async def test_a_person_made_a_screen_is_no_longer_last_to_leave(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, SCREEN, "home")
    await hass.async_block_till_done()
    set_person(hass, SCREEN, "not_home")
    await hass.async_block_till_done()
    assert await members(entry, "Last to leave") == [SCREEN]
    await add_profile(hass, entry, SCREEN, shared_screen=True)
    assert await members(entry, "Last to leave") == []


async def test_a_person_always_at_home_counts_as_somebody(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, "person.anna", None)
    await add_profile(hass, entry, "person.anna", home_entity="always")
    assert entry.runtime_data.hub.resolver.presence.home == {"person.anna"}


async def test_speech_is_dropped_while_only_a_screen_is_home(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    mobile_app_device: AddDevice,
    fake_speakers: FakeSpeakers,
) -> None:
    await home(hass, mobile_app_device)
    await add_screen(hass, entry)
    await add_policy(
        hass, entry, "Quiet house", type="presence", channels=["speak"], presence_then="drop"
    )
    move(hass, "person.anna", "not_home")
    move(hass, "person.ben", "not_home")
    say = {"channels": ["speak"], "to": {"speak": {"recipients": [fake_speakers.plain_player]}}}
    await send(hass, entry, severity="warning", **say)
    assert not fake_speakers.play_media


# Presence holds ------------------------------------------------------------------------------


async def send_popup(hass: HomeAssistant, entry: MockConfigEntry, target: dict[str, Any]) -> None:
    await send(hass, entry, severity="warning", channels=["popup"], to={"popup": target})


async def test_a_hold_that_could_never_end_is_not_applied(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    await add_policy(
        hass, entry, "On leaving", type="presence", channels=["popup"], presence_when="in"
    )
    await send_popup(hass, entry, {"recipients": [SCREEN]})
    assert popups(entry, "screen-id") == ["m"]


async def test_a_hold_with_a_maximum_wait_still_holds_a_screen(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    await add_policy(
        hass,
        entry,
        "On leaving",
        type="presence",
        channels=["popup"],
        presence_when="in",
        max_wait=30,
    )
    await send_popup(hass, entry, {"recipients": [SCREEN]})
    assert popups(entry, "screen-id") == []


async def test_a_drop_still_applies_to_a_screen(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    await add_policy(
        hass,
        entry,
        "Never here",
        type="presence",
        channels=["popup"],
        presence_when="in",
        presence_then="drop",
    )
    await send_popup(hass, entry, {"recipients": [SCREEN]})
    assert popups(entry, "screen-id") == []


async def test_speech_is_said_when_somebody_is_always_home_and_the_rule_holds_for_that(
    hass: HomeAssistant, entry: MockConfigEntry, fake_speakers: FakeSpeakers
) -> None:
    set_person(hass, "person.anna", None)
    await add_profile(hass, entry, "person.anna", home_entity="always")
    await add_policy(
        hass,
        entry,
        "Only to an empty house",
        type="presence",
        channels=["speak"],
        household_who="somebody",
    )
    say = {"channels": ["speak"], "to": {"speak": {"recipients": [fake_speakers.plain_player]}}}
    await send(hass, entry, severity="warning", **say)
    assert len(fake_speakers.play_media) == 1


async def test_making_a_recipient_a_screen_releases_what_waits_for_it(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, SCREEN, "home", user_id="screen-id")
    await add_policy(
        hass, entry, "On leaving", type="presence", channels=["popup"], presence_when="in"
    )
    await send_popup(hass, entry, {"recipients": [SCREEN]})
    assert popups(entry, "screen-id") == []
    await add_profile(hass, entry, SCREEN, shared_screen=True)
    await settle(hass, entry)
    assert popups(entry, "screen-id") == ["m"]


async def test_a_zone_made_fixed_releases_what_waits_for_it(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, "person.anna", "work", user_id="anna-id")
    await add_policy(
        hass,
        entry,
        "After work",
        type="presence",
        channels=["popup"],
        zone="zone.work",
        presence_when="in",
    )
    await send_popup(hass, entry, {"recipients": ["person.anna"]})
    assert popups(entry, "anna-id") == []
    await add_profile(hass, entry, "person.anna", zone_entities={"zone.work": "always"})
    await settle(hass, entry)
    assert popups(entry, "anna-id") == ["m"]


# Fallback and failures -----------------------------------------------------------------------


async def empty_house(hass: HomeAssistant, entry: MockConfigEntry, home: Household) -> None:
    await add_screen(hass, entry)
    await add_policy(hass, entry, "Tell Ben", **FALLBACK)
    move(hass, "person.anna", "not_home")
    move(hass, "person.ben", "not_home")
    await hass.async_block_till_done()


async def test_a_message_that_reached_only_a_screen_reached_nobody(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    household = await home(hass, mobile_app_device)
    await empty_house(hass, entry, household)
    await send_popup(hass, entry, {"audience": "At home"})
    assert popups(entry, "screen-id") == ["m"]
    assert len(pushes(household.ben)) == 1


async def test_a_call_that_names_only_a_screen_counts_as_reached(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    household = await home(hass, mobile_app_device)
    await empty_house(hass, entry, household)
    await send_popup(hass, entry, {"recipients": [SCREEN]})
    assert not pushes(household.ben)


async def test_a_screen_named_beside_a_person_does_not_count(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    household = await home(hass, mobile_app_device)
    await empty_house(hass, entry, household)
    set_person(hass, "person.cleo", None)  # no user: the popup cannot reach her
    await send_popup(hass, entry, {"recipients": [SCREEN, "person.cleo"]})
    assert len(pushes(household.ben)) == 1


async def test_a_person_at_home_beside_the_screen_counts(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    household = await home(hass, mobile_app_device)
    await add_screen(hass, entry)
    await add_policy(hass, entry, "Tell Ben", **FALLBACK)
    move(hass, "person.ben", "not_home")
    await send_popup(hass, entry, {"audience": "At home"})
    assert not pushes(household.ben)


async def test_a_screen_without_the_channel_is_left_out_without_a_failure(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    household = await home(hass, mobile_app_device)
    await add_screen(hass, entry)
    failed = async_capture_events(hass, FAILED_EVENT)
    await send(hass, entry, severity="warning", to={"push": {"audience": "At home"}})
    assert len(pushes(household.anna)) == 1
    assert not failed
    rows = entry.runtime_data.hub.ledger.for_message("m")
    assert SCREEN not in [r.recipient for r in rows]


async def test_a_screen_that_accepts_push_but_has_no_phone_is_left_out(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    await home(hass, mobile_app_device)
    await add_screen(hass, entry, channels=["banner", "push", "popup"])
    failed = async_capture_events(hass, FAILED_EVENT)
    await send(hass, entry, severity="warning", to={"push": {"audience": "At home"}})
    assert not failed


async def test_a_screen_named_by_a_call_still_reports_a_channel_it_does_not_accept(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    failed = async_capture_events(hass, FAILED_EVENT)
    await send(hass, entry, severity="warning", to={"push": {"recipients": [SCREEN]}})
    assert [f.data["failed"][0]["reason"] for f in failed] == ["channel_not_accepted"]


async def test_a_deliver_that_reaches_only_a_screen_leaves_the_fallback(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    household = await home(hass, mobile_app_device)
    await empty_house(hass, entry, household)
    await add_policy(
        hass,
        entry,
        "Also on screens",
        type="deliver",
        channels=["popup"],
        targets={"popup": {"audience": "At home"}},
    )
    await send(hass, entry, severity="warning", to={"push": {"audience": "At home"}})
    assert popups(entry, "screen-id") == ["m"]
    assert len(pushes(household.ben)) == 1


# Dismissal -----------------------------------------------------------------------------------


async def test_a_screen_does_not_have_to_dismiss(
    hass: HomeAssistant, entry: MockConfigEntry, mobile_app_device: AddDevice
) -> None:
    await home(hass, mobile_app_device)
    await add_screen(hass, entry)
    await send_popup(hass, entry, {"recipients": ["person.anna", SCREEN]})
    manager = entry.runtime_data
    banner = manager.banners["m"]
    assert not _dismissed_by_all(manager, banner)
    manager.dismiss("m", "anna-id")
    await settle(hass, entry)
    assert _dismissed_by_all(manager, manager.banners["m"])


async def test_a_message_only_to_a_screen_leaves_when_the_screen_dismisses(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    await send_popup(hass, entry, {"recipients": [SCREEN]})
    manager = entry.runtime_data
    manager.dismiss("m", "screen-id")
    await settle(hass, entry)
    assert _dismissed_by_all(manager, manager.banners["m"])


# The form ------------------------------------------------------------------------------------


async def configure(hass: HomeAssistant, entry: MockConfigEntry, **data: Any) -> Any:
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "recipient_profile"), context={"source": "user"}
    )
    return await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"person": SCREEN, "channels": ["banner", "popup"], **data}
    )


def stored(entry: MockConfigEntry) -> dict[str, Any]:
    (sub,) = [s for s in entry.subentries.values() if s.subentry_type == "recipient_profile"]
    return dict(sub.data)


async def test_the_form_stores_a_shared_screen(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    set_person(hass, SCREEN, None)
    result = await configure(hass, entry, shared_screen=True, screen_zone="zone.work")
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert stored(entry)["shared_screen"] is True
    assert stored(entry)["screen_zone"] == "zone.work"
    profile = entry.runtime_data.hub.resolver.profile(SCREEN)
    assert (profile.screen, profile.screen_zone) == (True, "zone.work")


async def test_a_screen_at_home_stores_no_zone_and_a_person_stores_neither(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, SCREEN, None)
    await configure(hass, entry, shared_screen=False, screen_zone="zone.work")
    assert "shared_screen" not in stored(entry) and "screen_zone" not in stored(entry)


async def test_the_form_stores_a_fixed_home(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    set_person(hass, SCREEN, None)
    result = await configure(hass, entry, home_fixed="never", zone_entities={"zone.work": "always"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert stored(entry)["home_entity"] == "never"
    assert stored(entry)["zone_entities"] == {"zone.work": "always"}


async def test_the_form_refuses_a_fixed_home_beside_an_entity(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, SCREEN, None)
    result = await configure(hass, entry, home_fixed="always", home_entity="input_boolean.screen")
    assert result["errors"] == {"home_fixed": "home_two_sources"}


async def test_reconfiguring_shows_a_fixed_home_in_its_own_field(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, SCREEN, None)
    subentry = await add_profile(hass, entry, SCREEN, channels=["banner"], home_entity="always")
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "recipient_profile"),
        context={"source": "reconfigure", "subentry_id": subentry.subentry_id},
    )
    suggested = {
        str(key): key.description.get("suggested_value")
        for key in result["data_schema"].schema
        if key.description
    }
    assert suggested["home_fixed"] == "always"
    assert suggested.get("home_entity") is None


async def test_a_screen_without_stored_channels_takes_banner_and_popup(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    assert entry.runtime_data.hub.resolver.profile(SCREEN).channels == ("banner", "popup")


async def test_a_screen_can_be_named_as_a_recipient(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_screen(hass, entry)
    resolver = entry.runtime_data.hub.resolver
    result = await resolver.resolve({"recipients": [SCREEN]}, "popup", "info")
    assert [(r.key, r.unattended) for r in result.recipients] == [(SCREEN, False)]


# The Audiences page --------------------------------------------------------------------------


async def audience_view(hass: HomeAssistant, entry: MockConfigEntry, name: str) -> dict[str, Any]:
    view = await editors(hass, entry.runtime_data, entry)
    return next(a for a in view["audiences"] if a["name"] == name)


async def test_an_audience_says_who_it_leaves_out_and_why(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    set_person(hass, "person.anna", None)
    set_person(hass, "person.ben", "home")
    await add_profile(hass, entry, "person.ben", enabled=False)
    view = await audience_view(hass, entry, "At home")
    assert view["left_out"] == [
        {"person": "person.anna", "reason": "presence_unknown"},
        {"person": "person.ben", "reason": "recipient_disabled"},
    ]
