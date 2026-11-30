"""Custom channels: the user's own channel mapped to one notify call (D-301, D-302)."""

from typing import Any

import probatio as vol
import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant import config_entries
from homeassistant.components.notify import NotifyEntityFeature
from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.service import SERVICE_DESCRIPTION_CACHE
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
    async_mock_service,
)
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.heads_up.const import DOMAIN
from custom_components.heads_up.diagnostics import async_get_config_entry_diagnostics
from custom_components.heads_up.hub.custom import suggested_id
from custom_components.heads_up.hub.panel_data import attention

from ..test_rules import add_rule, rule_id, set_state
from .helpers import set_person, settle
from .policy_support import add_policy, wait

TV = "custom_tv"
CHAT = "custom_chat"


def channel_data(channel_id: str, **data: Any) -> dict[str, Any]:
    if data.get("target_mode") == "person_target":
        kind: dict[str, Any] = {}
    elif "service" in data:
        kind = {"target_kind": "service"}
    else:
        kind = {"target_kind": "entity", "entity_id": "notify.tv"}
    return {"channel_id": channel_id, "target_mode": "fixed", **kind, **data}


async def add_channel(
    hass: HomeAssistant, entry: MockConfigEntry, channel_id: str = TV, **data: Any
) -> ConfigSubentry:
    subentry = ConfigSubentry(
        data=channel_data(channel_id, **data),
        subentry_type="channel",
        title=channel_id.removeprefix("custom_").title(),
        unique_id=None,
    )
    hass.config_entries.async_add_subentry(entry, subentry)
    await hass.async_block_till_done()
    return subentry


def set_notify_entity(
    hass: HomeAssistant, state: str = "unknown", *, title: bool = True, entity: str = "notify.tv"
) -> None:
    features = int(NotifyEntityFeature.TITLE) if title else 0
    hass.states.async_set(entity, state, {"supported_features": features})


@pytest.fixture
def tv(hass: HomeAssistant) -> list[ServiceCall]:
    set_notify_entity(hass)
    return async_mock_service(hass, "notify", "send_message")


async def call(
    hass: HomeAssistant, entry: MockConfigEntry, service: str = "notify", **data: Any
) -> dict[str, Any]:
    if service == "notify":
        data = {"id": "m", "message": "Door open", "channels": [TV], "severity": "warning", **data}
    result = await hass.services.async_call(
        DOMAIN, service, data, blocking=True, return_response=True
    )
    await settle(hass, entry)
    assert result is not None
    return dict(result)


def reasons(entry: MockConfigEntry, channel: str = TV) -> list[tuple[str, str | None]]:
    entries = entry.runtime_data.hub.trace.entries("m")
    return [(e["result"], e["reason"]) for e in reversed(entries) if e["channel"] == channel]


# The form --------------------------------------------------------------------------------


async def run(
    hass: HomeAssistant, entry: MockConfigEntry, data: dict[str, Any], sub: str | None = None
) -> dict[str, Any]:
    context: dict[str, Any] = {"source": config_entries.SOURCE_USER}
    if sub is not None:
        context = {"source": config_entries.SOURCE_RECONFIGURE, "subentry_id": sub}
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "channel"), context=context
    )
    assert result["type"] is FlowResultType.FORM
    done = await hass.config_entries.subentries.async_configure(result["flow_id"], data)
    await hass.async_block_till_done()
    return dict(done)


def channels(entry: MockConfigEntry) -> list[ConfigSubentry]:
    return [s for s in entry.subentries.values() if s.subentry_type == "channel"]


FORM = {"name": "Living room TV", "target_kind": "entity", "entity_id": "notify.tv"}


async def test_add_a_channel_makes_the_id_from_the_name(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    result = await run(hass, entry, FORM)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    (sub,) = channels(entry)
    assert sub.title == "Living room TV"
    assert dict(sub.data) == {
        "channel_id": "custom_living_room_tv",
        "target_mode": "fixed",
        "target_kind": "entity",
        "entity_id": "notify.tv",
        "quiet": "send",
        "per_minute": 10,
    }
    assert entry.runtime_data.hub.channels.custom_ids() == ["custom_living_room_tv"]


async def test_a_given_id_gets_the_prefix_and_a_service_channel_keeps_its_fields(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    async_mock_service(hass, "notify", "family")
    result = await run(
        hass,
        entry,
        {
            "name": "Chat",
            "channel_id": "chat",
            "target_kind": "service",
            "service": "notify.family",
            "entity_id": "notify.ignored",
            "service_target": ["123", " "],
            "service_data": {"silent": True},
            "title": "{severity}: {title}",
            "quiet": "skip",
            "per_minute": 3,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert dict(channels(entry)[0].data) == {
        "channel_id": "custom_chat",
        "target_mode": "fixed",
        "target_kind": "service",
        "service": "family",
        "service_target": ["123"],
        "service_data": {"silent": True},
        "title": "{severity}: {title}",
        "quiet": "skip",
        "per_minute": 3,
    }


def test_a_suggested_id_is_numbered_when_taken() -> None:
    assert suggested_id("TV", set()) == "custom_tv"
    assert suggested_id("TV", {"custom_tv", "custom_tv_2"}) == "custom_tv_3"
    assert len(suggested_id("x" * 90, set())) <= 47


@pytest.mark.parametrize(
    ("change", "errors"),
    [
        ({"name": " "}, {"name": "name_required"}),
        ({"channel_id": "My TV"}, {"channel_id": "channel_id_invalid"}),
        ({"entity_id": "notify.gone"}, {"entity_id": "notify_entity_not_found"}),
        ({"target_kind": "service"}, {"service": "notify_service_required"}),
        (
            {"target_kind": "service", "service": "nothing"},
            {"service": "notify_service_unknown"},
        ),
        (
            {"target_kind": "service", "service": "send_message"},
            {"service": "notify_service_unknown"},
        ),
        ({"message": "{person}"}, {"message": "custom_template_placeholder"}),
        ({"title": "x" * 201}, {"title": "custom_template_too_long"}),
    ],
)
async def test_the_form_refuses(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    change: dict[str, Any],
    errors: dict[str, str],
) -> None:
    result = await run(hass, entry, {**FORM, **change})
    assert result["type"] is FlowResultType.FORM and result["errors"] == errors
    assert result["description_placeholders"]["allowed"].startswith("{severity}")


async def test_name_and_id_are_unique(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry)
    result = await run(hass, entry, {**FORM, "name": "tv", "channel_id": "custom_tv"})
    assert result["errors"] == {"name": "name_exists", "channel_id": "channel_id_exists"}


async def test_reconfigure_keeps_the_id_and_a_missing_destination(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    sub = await add_channel(hass, entry)
    hass.states.async_remove("notify.tv")
    result = await run(hass, entry, {**FORM, "name": "Renamed"}, sub.subentry_id)
    assert result["reason"] == "reconfigure_successful"
    (changed,) = channels(entry)
    assert changed.title == "Renamed" and changed.data["channel_id"] == TV
    (config,) = entry.runtime_data.hub.channels.custom()
    assert config.name == "Renamed"


# Delivery --------------------------------------------------------------------------------


async def test_a_notify_entity_gets_title_and_message(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry)
    result = await call(hass, entry, title="Front door")
    assert result["channels"][TV]["sent"] == 1
    (sent,) = tv
    assert sent.data == {"entity_id": "notify.tv", "message": "Door open", "title": "Front door"}
    assert entry.runtime_data.hub.ledger.rows[("m", TV, "")].state.value == "sent"


async def test_no_title_stays_no_title(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry)
    await call(hass, entry)
    assert tv[0].data == {"entity_id": "notify.tv", "message": "Door open"}


async def test_an_entity_without_titles_gets_it_in_front_of_the_text(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    set_notify_entity(hass, title=False)
    await add_channel(hass, entry)
    await call(hass, entry, title="Front door")
    assert tv[0].data == {"entity_id": "notify.tv", "message": "Front door\nDoor open"}


async def test_templates_take_the_placeholders(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry, title="{severity}: {title}", message="{message} ({id}, {tag})")
    await call(hass, entry, tag="doors")
    assert tv[0].data["title"] == "Warning: Door open"
    assert tv[0].data["message"] == "Door open (m, doors)"


async def test_a_notify_action_gets_target_and_data(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    calls = async_mock_service(hass, "notify", "family")
    await add_channel(
        hass, entry, CHAT, service="family", service_target=["123"], service_data={"silent": True}
    )
    await call(hass, entry, channels=[CHAT], title="T")
    assert calls[0].data == {
        "message": "Door open",
        "title": "T",
        "target": ["123"],
        "data": {"silent": True},
    }


@pytest.mark.parametrize(
    ("state", "reason"), [(None, "target_missing"), ("unavailable", "target_unavailable")]
)
async def test_an_entity_that_cannot_receive_is_a_failed_delivery(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    state: str | None,
    reason: str,
) -> None:
    events = async_capture_events(hass, f"{DOMAIN}_delivery_failed")
    await add_channel(hass, entry)
    if state is None:
        hass.states.async_remove("notify.tv")
    else:
        set_notify_entity(hass, state)
    await call(hass, entry)
    assert tv == [] and reasons(entry) == [("failed", reason)]
    assert events[0].data["channel"] == TV


async def test_a_missing_action_and_a_raising_one_fail_and_the_message_stays(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_channel(hass, entry, CHAT, service="family")
    await call(hass, entry, channels=[CHAT])
    assert reasons(entry, CHAT) == [("failed", "service_not_found")]

    async def broken(_call: ServiceCall) -> None:
        raise HomeAssistantError("no")

    hass.services.async_register("notify", "family", broken)
    await call(hass, entry, id="m", channels=[CHAT], message="again")
    assert reasons(entry, CHAT)[-1] == ("failed", "send_failed")
    assert "m" in entry.runtime_data.banners


async def test_an_update_never_sends_again_and_nothing_is_taken_back(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry)
    await call(hass, entry)
    for number in range(3):
        result = await call(hass, entry, message=f"Update {number}")
        assert result["channels"][TV]["sent"] == 0
        assert [r["reason"] for r in result["reasons"]] == ["already_sent"]
    assert len(tv) == 1
    assert entry.runtime_data.hub.ledger.rows[("m", TV, "")].state.value == "sent"
    await call(hass, entry, "clear_notifications", channels=[TV])
    assert len(tv) == 1 and "m" not in entry.runtime_data.banners


async def test_the_cap_per_minute_lets_critical_through(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await add_channel(hass, entry, per_minute=1)
    await call(hass, entry, id="a")
    await call(hass, entry, id="m")
    assert len(tv) == 1 and reasons(entry) == [("skipped", "rate_limited")]
    await call(hass, entry, id="c", severity="critical")
    assert len(tv) == 2
    await wait(hass, entry, freezer, 2)
    await call(hass, entry, id="d")
    assert len(tv) == 3


async def test_a_new_wait_after_an_update_does_not_send_again(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    """As mail and speech (D-311), for a channel without recipients."""
    await add_channel(hass, entry)
    hass.states.async_set("binary_sensor.leak", "on")
    wet = {"condition": {"entity_id": "binary_sensor.leak", "state": "on", "for": 60}}
    await call(hass, entry, **wet)
    await wait(hass, entry, freezer, 1.1)
    assert len(tv) == 1
    waiting = await call(hass, entry, message="Still", **wet)
    assert waiting["status"] == "waiting"
    assert [r["reason"] for r in waiting["reasons"]] == ["already_sent"]
    await wait(hass, entry, freezer, 1.1)
    assert entry.runtime_data.banners["m"].active and len(tv) == 1
    assert entry.runtime_data.hub.ledger.rows[("m", TV, "")].state.value == "sent"


# The action ------------------------------------------------------------------------------


async def test_an_unknown_channel_is_refused_with_the_existing_ones(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry)
    for service, data in (
        ("notify", {"message": "x", "severity": "info", "channels": ["custom_tvv"]}),
        ("clear_notifications", {"channels": ["custom_tvv"]}),
    ):
        with pytest.raises(ServiceValidationError) as err:
            await hass.services.async_call(DOMAIN, service, data, blocking=True)
        assert err.value.translation_key == "unknown_channel_hint"
        assert err.value.translation_placeholders is not None
        assert err.value.translation_placeholders["suggestion"] == TV
    with pytest.raises(vol.Invalid):
        await call(hass, entry, channels=["telegram"])


async def test_a_custom_channel_takes_no_target(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    set_person(hass, "person.anna", "home")
    await add_channel(hass, entry)
    with pytest.raises(ServiceValidationError) as err:
        await call(hass, entry, to={TV: {"recipients": ["person.anna"]}})
    assert err.value.translation_key == "channel_takes_no_target"
    # The shared recipients are for the channels that take people.
    await call(hass, entry, channels=["banner", TV], recipients=["person.anna"])
    assert len(tv) == 1
    assert entry.runtime_data.banners["m"].targets.keys() == {"banner"}


async def test_a_dry_run_shows_the_channel_and_sends_nothing(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry)
    result = await call(hass, entry, dry_run=True)
    assert [(r["channel"], r["result"]) for r in result["rows"]] == [(TV, "sent")]
    assert tv == []


async def test_the_action_forms_list_the_channels(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    def options(action: str) -> list[Any]:
        described = hass.data[SERVICE_DESCRIPTION_CACHE][(DOMAIN, action)]
        return list(described["fields"]["channels"]["selector"]["select"]["options"])

    # Without a custom channel nothing replaces what services.yaml describes.
    assert (DOMAIN, "notify") not in hass.data.get(SERVICE_DESCRIPTION_CACHE, {})
    sub = await add_channel(hass, entry)
    for action in ("notify", "clear_notifications"):
        listed = options(action)
        assert {"value": TV, "label": "Tv"} in listed
        assert {"value": "banner", "label": "banner"} in listed
    hass.config_entries.async_remove_subentry(entry, sub.subentry_id)
    await hass.async_block_till_done()
    assert "banner" in options("notify") and "persistent" in options("clear_notifications")


# Policies and watch rules ----------------------------------------------------------------


async def test_a_deliver_policy_reaches_it_from_an_action_and_a_watch_rule(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry)
    await add_policy(hass, entry, "To the TV", type="deliver", channels=[TV])
    await call(hass, entry, channels=["banner"])
    assert len(tv) == 1
    await set_state(hass, "on")
    sub = add_rule(hass, entry)
    await settle(hass, entry)
    assert len(tv) == 2
    assert (rule_id(sub), TV, "") in entry.runtime_data.hub.ledger.rows


async def test_escalation_and_reminder_send_to_it_again(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await add_channel(hass, entry)
    await add_policy(hass, entry, "Later", type="escalation", after_minutes=5, channels=[TV])
    await add_policy(hass, entry, "Again", type="reminder", every_minutes=10, max_count=1)
    await call(hass, entry)
    assert len(tv) == 1
    await wait(hass, entry, freezer, 6)
    assert len(tv) == 2
    await wait(hass, entry, freezer, 6)
    assert len(tv) == 3


async def test_a_fallback_uses_it_when_nobody_was_reached(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    set_person(hass, "person.anna", "home")
    await add_channel(hass, entry)
    await add_policy(hass, entry, "Else", type="fallback", when="both", channels=[TV])
    await call(hass, entry, channels=["push"], recipients=["person.anna"])
    assert len(tv) == 1


@pytest.mark.parametrize(
    ("setting", "sent", "reason"), [("send", 1, None), ("skip", 0, "quiet_hours")]
)
async def test_send_quietly_follows_the_channel_setting(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
    setting: str,
    sent: int,
    reason: str | None,
) -> None:
    await hass.config.async_set_time_zone("UTC")
    freezer.move_to("2026-11-03 23:00:00+00:00")
    await add_channel(hass, entry, quiet=setting)
    await add_policy(
        hass,
        entry,
        "Night",
        type="quiet_hours",
        from_time="22:00",
        to_time="07:00",
        action="quiet",
    )
    preview = await call(hass, entry, dry_run=True)
    assert [(r["result"], r["reason"]) for r in preview["rows"]] == [
        ("skipped" if reason else "sent", reason)
    ]
    await call(hass, entry)
    assert len(tv) == sent
    assert reasons(entry)[-1] == ("skipped" if reason else "sent", reason)


async def test_a_summary_goes_to_it(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    await add_channel(hass, entry)
    await add_policy(hass, entry, "Digest", type="summarize", summary_every=5)
    await call(hass, entry)
    assert tv == []
    await wait(hass, entry, freezer, 6)
    assert len(tv) == 1 and "Door open" in tv[0].data["message"]


async def test_a_policy_naming_a_deleted_channel_says_so_and_delivers_the_rest(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    freezer: FrozenDateTimeFactory,
) -> None:
    chat = async_mock_service(hass, "notify", "family")
    sub = await add_channel(hass, entry)
    await add_channel(hass, entry, CHAT, service="family")
    await add_policy(hass, entry, "Later", type="escalation", after_minutes=5, channels=[TV, CHAT])
    hass.config_entries.async_remove_subentry(entry, sub.subentry_id)
    await hass.async_block_till_done()
    found = attention(hass, entry.runtime_data, entry)
    assert ("policy_channel", "Later") in [(a["kind"], a["subject"]) for a in found]
    await call(hass, entry, channels=["banner"])
    await wait(hass, entry, freezer, 6)
    assert tv == [] and len(chat) == 1
    assert reasons(entry) == [("skipped", "channel_unavailable")]


async def test_a_stored_message_survives_the_loss_of_its_channel(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    sub = await add_channel(hass, entry)
    await call(hass, entry)
    hass.config_entries.async_remove_subentry(entry, sub.subentry_id)
    await hass.async_block_till_done()
    assert await hass.config_entries.async_reload(entry.entry_id)
    await settle(hass, entry)
    await call(hass, entry, "clear_notifications", id="m")
    assert "m" not in entry.runtime_data.banners
    assert entry.runtime_data.hub.channels.get(TV).available is False


async def test_the_channel_is_there_after_a_restart_and_nothing_is_sent_twice(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    await add_channel(hass, entry)
    await call(hass, entry)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await settle(hass, entry)
    assert entry.runtime_data.hub.channels.custom_ids() == [TV]
    assert len(tv) == 1


async def test_the_inbox_keeps_no_copy_of_a_fixed_destination(
    hass: HomeAssistant, entry: MockConfigEntry, tv: list[ServiceCall]
) -> None:
    entry.runtime_data.options["inbox_all_notifications"] = True
    set_person(hass, "person.anna", "home", user_id="anna-id")
    await add_channel(hass, entry)
    await call(hass, entry)
    assert entry.runtime_data.hub.inbox.people() == []


# The panel -------------------------------------------------------------------------------


async def ws(client: Any, number: int, kind: str, **data: Any) -> dict[str, Any]:
    await client.send_json({"id": number, "type": f"heads_up/{kind}", **data})
    return dict(await client.receive_json())


async def test_the_panel_lists_tests_and_warns(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    tv: list[ServiceCall],
    hass_ws_client: WebSocketGenerator,
) -> None:
    await add_channel(hass, entry)
    await add_channel(hass, entry, CHAT, service="family", service_data={"token": "secret"})
    await add_policy(hass, entry, "To the TV", type="deliver", channels=[TV])
    client = await hass_ws_client(hass)

    assert (await ws(client, 1, "custom_channels"))["result"] == [
        {"id": TV, "name": "Tv", "per_person": False},
        {"id": CHAT, "name": "Chat", "per_person": False},
    ]

    config = (await ws(client, 2, "panel_config"))["result"]
    listed = {c["channel_id"]: c for c in config["custom_channels"]}
    assert listed[TV]["used_by"] == ["To the TV"] and listed[TV]["problem"] is None
    assert listed[CHAT]["problem"] == "missing"
    assert {"id": "notify.tv", "name": "notify.tv"} in config["choices"]["notify_entities"]

    tried = await ws(client, 3, "channel_test", channel_id=TV)
    assert tried["result"] == {"result": "sent", "reason": None} and len(tv) == 1
    tried = await ws(client, 4, "channel_test", channel_id=CHAT)
    assert tried["result"] == {"result": "failed", "reason": "service_not_found"}
    assert (await ws(client, 5, "channel_test", channel_id="custom_no"))["error"][
        "code"
    ] == "not_found"

    attention = (await ws(client, 6, "panel_overview"))["result"]["attention"]
    assert [(a["kind"], a["subject"]) for a in attention if a["page"] == "channels"] == [
        ("channel_target_missing", "Chat")
    ]

    reach = (await ws(client, 7, "panel_reach"))["result"]
    assert reach["channels"][-2:] == [TV, CHAT]
    assert reach["cells"][TV]["info"]["state"] == "shown"
    assert reach["cells"][CHAT]["info"]["state"] == "not_set_up"

    planned = await ws(client, 8, "hub_plan", message="x", severity="info", channels=[TV])
    assert {r["channel"] for r in planned["result"]["rows"]} == {TV}  # the policy adds a row
    refused = await ws(client, 9, "hub_plan", message="x", severity="info", channels=["custom_no"])
    assert refused["error"]["code"] == "unknown_channel"


async def test_diagnostics_hide_the_target_and_the_extra_data(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await add_channel(
        hass, entry, CHAT, service="family", service_target=["123"], service_data={"token": "s3"}
    )
    found = await async_get_config_entry_diagnostics(hass, entry)
    assert "s3" not in str(found) and "123" not in str(found["subentries"])
