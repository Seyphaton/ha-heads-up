"""The rule flow, the panel data and the live count of multi-entity rules (DESIGN §33)."""

from typing import Any

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.heads_up.hub.engine import source_key

from .test_multi_rules import add, battery
from .test_multi_summary import summary
from .test_rules import rule_id


async def submit(hass: HomeAssistant, entry: MockConfigEntry, **data: Any) -> Any:
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "rule"), context={"source": SOURCE_USER}
    )
    return await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {"name": "Low", "message": "{name} low", "severity": "warning", **data},
    )


def stored(entry: MockConfigEntry) -> dict[str, Any]:
    return dict(next(s for s in entry.subentries.values() if s.subentry_type == "rule").data)


async def test_the_flow_stores_filters_and_no_entity(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    result = await submit(
        hass,
        entry,
        entity_pattern=" sensor.*_battery ",
        operator="below",
        state=["15"],
        labels=[],
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    data = stored(entry)
    assert data["entity_pattern"] == "sensor.*_battery"
    assert "entity_id" not in data
    assert "labels" not in data


async def test_the_flow_rejects_an_entity_together_with_filters(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    hass.states.async_set("sensor.a", "1")
    result = await submit(hass, entry, entity_id="sensor.a", entity_pattern="sensor.*")
    assert result["errors"] == {"entity_id": "entity_and_filters"}


async def test_the_flow_stores_an_age_as_seconds(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    result = await submit(
        hass, entry, entity_pattern="sensor.*", operator="older_than", age={"hours": 24}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert stored(entry)["state"] == ["86400"]
    assert "age" not in stored(entry)


async def test_the_flow_asks_for_the_age(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    result = await submit(hass, entry, entity_pattern="sensor.*", operator="older_than")
    assert result["errors"] == {"age": "age_invalid"}


async def test_the_history_counts_a_match_for_its_rule(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await battery(hass, "door", 5)
    rule = await add(hass, entry)
    banner = next(iter(entry.runtime_data.rules.values()))
    assert source_key(banner) == rule_id(rule)


async def test_the_preview_counts_matches_and_those_that_meet_the_condition(
    hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client: WebSocketGenerator
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 90)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": "heads_up/rule_preview",
            "entity_pattern": "sensor.*_battery",
            "operator": "below",
            "state": ["15"],
        }
    )
    result = (await client.receive_json())["result"]
    assert result == {
        "matched": 2,
        "meeting": 1,
        "names": ["door battery", "window battery"],
        "limit": 50,
        "push_limit": 5,
    }


async def test_left_out_matches_are_listed_under_needs_attention(
    hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client: WebSocketGenerator
) -> None:
    for number in range(52):
        await battery(hass, f"s{number:02}", 5)
    await add(hass, entry)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "heads_up/panel_overview"})
    result = (await client.receive_json())["result"]
    found = [a for a in result["attention"] if a["kind"] == "rule_limit"]
    assert [(a["subject"], a["count"]) for a in found] == [("Rule", 2)]
    assert result["rules"]["items"][0]["shown"] == 50
    assert result["rules"]["items"][0]["matched"] == 52


async def test_the_flow_stores_a_summary_for_several_entities(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    result = await submit(hass, entry, entity_pattern="sensor.*", show="summary")
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert stored(entry)["show"] == "summary"


async def test_the_flow_does_not_store_the_default_show(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    await submit(hass, entry, entity_pattern="sensor.*", show="each")
    await hass.async_block_till_done()
    assert "show" not in stored(entry)


async def test_the_flow_ignores_show_for_one_entity(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    hass.states.async_set("sensor.a", "1")
    await submit(hass, entry, entity_id="sensor.a", show="summary")
    await hass.async_block_till_done()
    assert "show" not in stored(entry)


async def test_the_panel_says_a_rule_shows_a_summary(
    hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client: WebSocketGenerator
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    await summary(hass, entry)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "heads_up/panel_overview"})
    item = (await client.receive_json())["result"]["rules"]["items"][0]
    assert (item["summary"], item["shown"], item["matched"]) == (True, 1, 2)


async def test_the_overview_counts_the_summary_once(
    hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client: WebSocketGenerator
) -> None:
    await battery(hass, "door", 5)
    await battery(hass, "window", 5)
    await summary(hass, entry)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "heads_up/panel_overview"})
    result = (await client.receive_json())["result"]
    assert result["active"]["count"] == 1
