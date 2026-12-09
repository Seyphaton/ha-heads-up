"""Custom channels with a destination for each person (D-304, D-305)."""

from typing import Any

import probatio as vol
import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant import config_entries
from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.heads_up.diagnostics import async_get_config_entry_diagnostics
from custom_components.heads_up.hub.panel_data import attention

from ..test_rules import add_rule, rule_id, set_state
from .helpers import set_person, settle
from .policy_support import add_policy, wait
from .test_custom_channels import add_channel, call, reasons, set_notify_entity, ws

CHAT = "custom_chat"  # one action, a target value per person
APP = "custom_app"  # each person's own entity or action
ANNA = "person.anna"
BEN = "person.ben"


def add_profile(hass: HomeAssistant, entry: MockConfigEntry, person: str, **data: Any) -> None:
    body = {"person": person, "channels": ["banner", "inbox", CHAT, APP], "channels_v": 2, **data}
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(data=body, subentry_type="recipient_profile", title=person, unique_id=None),
    )


@pytest.fixture
def chat(hass: HomeAssistant) -> list[ServiceCall]:
    set_person(hass, ANNA, "home", user_id="anna-id")
    set_person(hass, BEN, "home", user_id="ben-id")
    return async_mock_service(hass, "notify", "family")


async def value_channel(hass: HomeAssistant, entry: MockConfigEntry, **data: Any) -> None:
    await add_channel(hass, entry, CHAT, target_mode="person_value", service="family", **data)


async def household(hass: HomeAssistant, entry: MockConfigEntry, **channel: Any) -> None:
    """The value channel, with Anna and Ben each holding a chat ID."""
    await value_channel(hass, entry, **channel)
    add_profile(hass, entry, ANNA, custom_targets={CHAT: {"values": ["111"]}})
    add_profile(hass, entry, BEN, custom_targets={CHAT: {"values": ["222", "333"]}})
    await hass.async_block_till_done()


def targets(calls: list[ServiceCall]) -> list[list[str]]:
    return sorted(c.data["target"] for c in calls)


async def send(hass: HomeAssistant, entry: MockConfigEntry, **data: Any) -> dict[str, Any]:
    return await call(hass, entry, **{"channels": [CHAT], "recipients": [ANNA, BEN], **data})


# The forms -------------------------------------------------------------------------------


async def run(
    hass: HomeAssistant, entry: MockConfigEntry, kind: str, data: dict[str, Any], sub: str = ""
) -> dict[str, Any]:
    context: dict[str, Any] = {"source": config_entries.SOURCE_USER}
    if sub:
        context = {"source": config_entries.SOURCE_RECONFIGURE, "subentry_id": sub}
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, kind), context=context
    )
    done = await hass.config_entries.subentries.async_configure(result["flow_id"], data)
    await hass.async_block_till_done()
    return dict(done)


def subentry(entry: MockConfigEntry, kind: str) -> ConfigSubentry:
    return next(s for s in entry.subentries.values() if s.subentry_type == kind)


async def test_a_channel_per_person_stores_no_destination_of_its_own(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    result = await run(
        hass,
        entry,
        "channel",
        {"name": "App", "target_mode": "person_target", "message": "{person}: {message}"},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert dict(subentry(entry, "channel").data) == {
        "channel_id": "custom_app",
        "target_mode": "person_target",
        "quiet": "send",
        "per_minute": 10,
        "message": "{person}: {message}",
    }


async def test_reconfigure_keeps_the_mode(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await value_channel(hass, entry)
    sub = subentry(entry, "channel")
    result = await run(
        hass, entry, "channel", {"name": "Chat", "service": "family"}, sub.subentry_id
    )
    assert result["reason"] == "reconfigure_successful"
    assert subentry(entry, "channel").data["target_mode"] == "person_value"


async def test_the_profile_form_keeps_destinations_and_accepted_channels(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await value_channel(hass, entry)
    await add_channel(hass, entry, APP, target_mode="person_target")
    result = await run(
        hass,
        entry,
        "recipient_profile",
        {
            "person": ANNA,
            "channels": ["banner", CHAT, APP],
            "custom_targets": {
                CHAT: {"values": [" 111 ", ""]},
                APP: {"service": "notify.family"},
                "custom_gone": {"entity_id": "notify.old"},
            },
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    data = subentry(entry, "recipient_profile").data
    assert data["channels"] == ["banner", CHAT, APP]
    assert data["custom_targets"] == {
        APP: {"service": "family"},
        CHAT: {"values": ["111"]},
        "custom_gone": {"entity_id": "notify.old"},
    }
    profile = entry.runtime_data.hub.resolver.profile(ANNA)
    assert CHAT in profile.channels and profile.custom_targets[CHAT] == {"values": ["111"]}


@pytest.mark.parametrize(
    ("channel", "value", "code"),
    [
        (CHAT, {"entity_id": "notify.x"}, "custom_target_invalid"),
        (APP, {"values": ["1"]}, "custom_target_invalid"),
        (APP, {"service": "nothing"}, "notify_service_unknown"),
        ("push", {"values": ["1"]}, "custom_target_invalid"),
    ],
)
async def test_the_profile_form_refuses_a_destination_that_does_not_fit(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    chat: list[ServiceCall],
    channel: str,
    value: dict[str, Any],
    code: str,
) -> None:
    await value_channel(hass, entry)
    await add_channel(hass, entry, APP, target_mode="person_target")
    result = await run(
        hass,
        entry,
        "recipient_profile",
        {"person": ANNA, "channels": ["banner"], "custom_targets": {channel: value}},
    )
    assert result["errors"] == {"custom_targets": code}


# Delivery --------------------------------------------------------------------------------


async def test_each_person_gets_a_call_with_their_value(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry, message="{person_id}: {message}", service_data={"silent": True})
    result = await send(hass, entry)
    assert result["channels"][CHAT]["sent"] == 2
    assert targets(chat) == [["111"], ["222", "333"]]
    assert sorted(c.data["message"] for c in chat) == ["anna: Door open", "ben: Door open"]
    assert all(c.data["data"] == {"silent": True} for c in chat)
    rows = entry.runtime_data.hub.ledger.rows
    assert rows[("m", CHAT, ANNA)].person == ANNA


async def test_each_person_gets_their_own_entity_or_action(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    set_notify_entity(hass, entity="notify.anna")
    entity = async_mock_service(hass, "notify", "send_message")
    await add_channel(hass, entry, APP, target_mode="person_target")
    add_profile(hass, entry, ANNA, custom_targets={APP: {"entity_id": "notify.anna"}})
    add_profile(hass, entry, BEN, custom_targets={APP: {"service": "family"}})
    await send(hass, entry, channels=[APP])
    assert entity[0].data == {"entity_id": "notify.anna", "message": "Door open"}
    assert chat[0].data == {"message": "Door open"}


async def test_a_person_must_accept_the_channel_and_have_a_destination(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await value_channel(hass, entry)
    add_profile(hass, entry, ANNA)  # accepts, nothing entered
    # Ben has no profile: no custom channel is accepted without one.
    result = await send(hass, entry)
    assert chat == []
    assert {(r["recipient"], r["reason"]) for r in result["reasons"]} == {
        (ANNA, "no_destination"),
        (BEN, "channel_not_accepted"),
    }


async def test_an_unticked_channel_keeps_the_destination_and_sends_nothing(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await value_channel(hass, entry)
    add_profile(hass, entry, ANNA, channels=["banner"], custom_targets={CHAT: {"values": ["1"]}})
    await send(hass, entry, recipients=[ANNA])
    assert chat == []


async def test_it_takes_the_recipients_or_audience_of_the_call_and_needs_one(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry)
    await call(hass, entry, channels=[CHAT], audience="binary_sensor.heads_up_audience_everyone")
    assert len(chat) == 2
    await call(hass, entry, id="n", channels=[CHAT], to={CHAT: {"recipients": [BEN]}})
    assert targets(chat[2:]) == [["222", "333"]]
    with pytest.raises(ServiceValidationError) as err:
        await call(hass, entry, channels=[CHAT])
    assert err.value.translation_key == "channel_needs_target"
    with pytest.raises((ServiceValidationError, vol.Invalid)):
        await call(hass, entry, channels=[CHAT], recipients=["person.nobody"])


async def test_an_update_does_not_send_again_and_a_snooze_end_does(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    chat: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await household(hass, entry)
    extra = {
        "snooze": "user",
        "snooze_options": [{"minutes": 5}],
        "channels": ["banner", CHAT],
        "recipients": [ANNA],
    }
    await send(hass, entry, **extra)
    await send(hass, entry, message="again", **extra)
    assert len(chat) == 1
    entry.runtime_data.snooze("m", "anna-id", 300)
    await settle(hass, entry)
    await wait(hass, entry, freezer, 6)
    assert len(chat) == 2


async def test_every_other_update_stays_silent(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry)
    for number in range(4):
        await send(hass, entry, message=f"m{number}")
    assert len(chat) == 2


async def test_the_inbox_keeps_a_copy_for_each_person_reached(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    entry.runtime_data.options["inbox_all_notifications"] = True
    await household(hass, entry)
    await send(hass, entry)
    inbox = entry.runtime_data.hub.inbox
    assert sorted(inbox.people()) == [ANNA, BEN]
    (item,) = inbox.items(ANNA)
    assert item.to_client()["via"] == [CHAT]


# Policies --------------------------------------------------------------------------------


async def test_a_policy_gives_it_people_for_an_action_and_a_watch_rule(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry)
    result = await run(
        hass,
        entry,
        "policy",
        {
            "name": "Also chat",
            "type": "deliver",
            "channels": [CHAT],
            f"{CHAT}_recipients": [ANNA],
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY, result
    assert subentry(entry, "policy").data["targets"] == {CHAT: {"recipients": [ANNA]}}
    await call(hass, entry, channels=["banner"])
    assert targets(chat) == [["111"]]
    await set_state(hass, "on")
    sub = add_rule(hass, entry)
    await settle(hass, entry)
    assert (rule_id(sub), CHAT, ANNA) in entry.runtime_data.hub.ledger.rows


async def test_a_policy_needs_a_target_for_it(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await value_channel(hass, entry)
    result = await run(
        hass, entry, "policy", {"name": "Also chat", "type": "deliver", "channels": [CHAT]}
    )
    assert result["errors"] == {f"{CHAT}_audience": "target_exclusive"}


async def test_a_policy_takes_the_people_of_the_call(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry)
    await add_policy(hass, entry, "Chat too", type="deliver", channels=[CHAT], targets_from="call")
    await call(hass, entry, channels=["inbox"], recipients=[BEN])
    assert targets(chat) == [["222", "333"]]


async def test_presence_with_no_channel_chosen_covers_it(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry)
    await add_policy(hass, entry, "Away", type="presence", presence_then="drop")
    set_person(hass, ANNA, "not_home", user_id="anna-id")
    await send(hass, entry)
    assert targets(chat) == [["222", "333"]]
    assert ("skipped", "presence") in reasons(entry, CHAT)


async def test_presence_with_chosen_channels_leaves_it_out(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry)
    result = await run(
        hass,
        entry,
        "policy",
        {
            "name": "Away",
            "type": "presence",
            "channels": ["push", "popup", "mail", "inbox"],
            "presence_then": "drop",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    # Exactly the built-in ones, chosen: stored, so the custom channel stays out.
    assert subentry(entry, "policy").data["channels"] == ["push", "popup", "mail", "inbox"]
    set_person(hass, ANNA, "not_home", user_id="anna-id")
    await send(hass, entry)
    assert len(chat) == 2


async def test_presence_can_name_a_channel_with_one_destination(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await add_channel(hass, entry, CHAT, service="family")
    result = await run(
        hass, entry, "policy", {"name": "Away", "type": "presence", "channels": [CHAT]}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY  # held for the household (D-319)
    assert subentry(entry, "policy").data["channels"] == [CHAT]


# Messages between people -----------------------------------------------------------------


async def test_people_can_write_to_each_other_on_it(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    chat: list[ServiceCall],
    hass_ws_client: WebSocketGenerator,
    hass_admin_user: Any,
) -> None:
    hass.config_entries.async_update_entry(entry, options={**entry.options, "inbox_messages": True})
    await hass.async_block_till_done()
    set_person(hass, ANNA, "home", user_id=hass_admin_user.id)
    await household(hass, entry)
    await add_channel(hass, entry, "custom_tv")
    client = await hass_ws_client(hass)

    answer = await ws(client, 1, "inbox_recipients")
    assert answer["success"], answer
    listed = answer["result"]
    assert listed["custom"] == [{"id": CHAT, "name": "Chat"}]
    ben = next(p for p in listed["recipients"] if p["person"] == BEN)
    assert CHAT in ben["channels"]
    assert "111" not in str(listed) and "222" not in str(listed)

    done = await ws(client, 2, "send_message", to=[BEN], text="Dinner", channels=[CHAT])
    assert done["success"], done
    await settle(hass, entry)
    assert targets(chat) == [["222", "333"]] and chat[0].data["message"] == "Dinner"

    refused = await ws(client, 3, "send_message", to=[BEN], text="x", channels=["custom_tv"])
    assert refused["error"]["code"] == "unknown_channel"
    state = (await ws(client, 4, "inbox_list"))["result"]
    assert state["channel_names"] == {CHAT: "Chat"}


# The panel -------------------------------------------------------------------------------


async def test_the_panel_tests_with_a_person_and_reports_a_missing_destination(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    chat: list[ServiceCall],
    hass_ws_client: WebSocketGenerator,
) -> None:
    await household(hass, entry)
    await add_channel(hass, entry, APP, target_mode="person_target")
    sub = next(
        s
        for s in entry.subentries.values()
        if s.subentry_type == "recipient_profile" and s.data["person"] == ANNA
    )
    hass.config_entries.async_update_subentry(
        entry,
        sub,
        data={**sub.data, "custom_targets": {APP: {"entity_id": "notify.gone"}}},
    )
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    assert (await ws(client, 1, "channel_test", channel_id=CHAT))["error"]["code"] == (
        "invalid_format"
    )
    tried = await ws(client, 2, "channel_test", channel_id=CHAT, person=BEN)
    assert tried["result"]["result"] == "sent" and targets(chat) == [["222", "333"]]

    found = attention(hass, entry.runtime_data, entry)
    assert [(a["kind"], a["subject"]) for a in found if a["kind"].startswith("channel_")] == [
        ("channel_person_missing", "App")
    ]
    reach = (await ws(client, 3, "panel_reach"))["result"]
    assert reach["cells"][CHAT]["info"]["state"] == "shown"
    config = (await ws(client, 4, "panel_config"))["result"]
    ben = next(p for p in config["profiles"] if p["person"] == BEN)
    assert ben["custom_targets"] == {CHAT: {"values": ["222", "333"]}}
    assert config["choices"]["recipients"][CHAT] == [ANNA, BEN]


async def test_a_dry_run_lists_the_people_and_sends_nothing(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry)
    result = await send(hass, entry, dry_run=True)
    assert sorted((r["recipient"], r["result"]) for r in result["rows"]) == [
        (ANNA, "sent"),
        (BEN, "sent"),
    ]
    assert chat == []


async def test_diagnostics_hide_the_destinations_of_people(
    hass: HomeAssistant, entry: MockConfigEntry, chat: list[ServiceCall]
) -> None:
    await household(hass, entry)
    await send(hass, entry)
    found = await async_get_config_entry_diagnostics(hass, entry)
    for secret in ("111", "222", "333"):
        assert f"'{secret}'" not in str(found)
