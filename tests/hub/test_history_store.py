"""The message history store: recent messages and the activity log survive a restart (D-324)."""

from datetime import timedelta
from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.heads_up.const import DOMAIN, HISTORY_KEY
from custom_components.heads_up.diagnostics import async_get_config_entry_diagnostics
from custom_components.heads_up.hub.activity import Activity, ActivityLog, RecentMessages

from ..conftest import CreateBanner
from ..test_restart import restart


def listed(entry: MockConfigEntry) -> dict[str, dict[str, Any]]:
    return {m["id"]: m for m in entry.runtime_data.hub.recent.listed()}


async def clear(hass: HomeAssistant, message_id: str) -> None:
    await hass.services.async_call(DOMAIN, "clear_notifications", {"id": message_id}, blocking=True)


async def test_a_message_that_ended_is_still_listed_with_its_text_after_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner
) -> None:
    await create(id="gone", message="Door was open", title="Door", severity="warning")
    await create(id="live", message="Still here", timeout=0)
    await clear(hass, "gone")
    before = listed(entry)["gone"]
    assert before["ended"]

    await restart(hass, entry)

    after = listed(entry)
    assert after["gone"] == before
    assert after["gone"]["message"] == "Door was open" and after["gone"]["title"] == "Door"
    assert after["live"]["ended"] is None
    assert list(after) == ["live", "gone"]  # newest first, as before


async def test_the_activity_log_survives_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner
) -> None:
    await create(id="a", message="x", timeout=0)
    await clear(hass, "a")
    before = entry.runtime_data.hub.log.latest()
    assert {e["kind"] for e in before} >= {"created", "cleared"}

    await restart(hass, entry)

    assert entry.runtime_data.hub.log.latest() == before


async def test_a_message_that_ended_while_home_assistant_was_stopped_is_marked_ended(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await create(id="short", message="x", timeout=60)
    assert listed(entry)["short"]["ended"] is None
    assert await hass.config_entries.async_unload(entry.entry_id)
    freezer.tick(timedelta(minutes=10))
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    found = listed(entry)["short"]
    assert found["ended"] and found["reason"] == "ended_while_stopped"


async def test_a_listed_message_that_still_shows_is_not_marked_ended(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await create(id="live", message="x", timeout=0)
    created = listed(entry)["live"]["created_at"]
    assert await hass.config_entries.async_unload(entry.entry_id)
    freezer.tick(timedelta(hours=3))
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert listed(entry)["live"]["ended"] is None
    assert listed(entry)["live"]["created_at"] == created


@pytest.mark.parametrize("options", [{"history_days": 7}])
async def test_entries_older_than_the_limit_are_dropped_but_shown_messages_stay(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await create(id="old", message="x")
    await create(id="live", message="y", timeout=0)
    await clear(hass, "old")
    assert await hass.config_entries.async_unload(entry.entry_id)
    freezer.tick(timedelta(days=8))
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert list(listed(entry)) == ["live"]
    assert [e for e in entry.runtime_data.hub.log.latest() if e["message_id"] == "old"] == []
    assert entry.runtime_data.hub.log.latest() == []  # its own entries are 8 days old too


async def test_lowering_the_limit_drops_old_entries_at_once(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    freezer: FrozenDateTimeFactory,
) -> None:
    await create(id="old", message="x")
    await clear(hass, "old")
    freezer.tick(timedelta(days=3))
    await create(id="new", message="y")
    await clear(hass, "new")
    assert set(listed(entry)) == {"old", "new"}

    hass.config_entries.async_update_entry(entry, options={**entry.options, "history_days": 2})
    await hass.async_block_till_done()

    assert set(listed(entry)) == {"new"}


async def test_the_limit_defaults_to_30_days(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert entry.runtime_data.options["history_days"] == 30


async def test_the_size_limit_still_applies_to_the_ended_messages_that_are_loaded(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
) -> None:
    for number in range(12):
        await create(id=f"m{number}", message="x")
        await clear(hass, f"m{number}")
    hass.config_entries.async_update_entry(entry, options={**entry.options, "recent_messages": 10})
    await restart(hass, entry)
    assert len(listed(entry)) == 10
    assert "m11" in listed(entry) and "m0" not in listed(entry)


@pytest.mark.parametrize(
    "stored",
    [
        "not an object",
        {"messages": "no", "log": 5},
        {"messages": [1, "x", {"id": 3}], "log": [{"kind": "created"}, "x"]},
    ],
)
async def test_a_damaged_store_is_ignored(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    stored: Any,
    options: dict[str, Any],
) -> None:
    hass_storage[HISTORY_KEY] = {
        "version": 1,
        "minor_version": 1,
        "key": HISTORY_KEY,
        "data": stored,
    }
    entry = MockConfigEntry(domain=DOMAIN, options=options)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert listed(entry) == {}
    assert entry.runtime_data.hub.log.latest() == []


async def test_clear_history_removes_ended_messages_and_the_log_but_keeps_shown_ones(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    create: CreateBanner,
    hass_storage: dict[str, Any],
) -> None:
    await create(id="gone", message="x")
    await create(id="live", message="y", timeout=0)
    await clear(hass, "gone")
    hub = entry.runtime_data.hub

    await hub.async_clear_history()

    assert list(listed(entry)) == ["live"]
    assert hub.log.latest() == []
    assert hub.stats.days == {}
    assert hass_storage[HISTORY_KEY]["data"]["log"] == []
    assert [m["id"] for m in hass_storage[HISTORY_KEY]["data"]["messages"]] == ["live"]


async def test_the_stats_clear_command_also_clears_the_message_history(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner, hass_ws_client: Any
) -> None:
    await create(id="gone", message="x")
    await clear(hass, "gone")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "heads_up/stats_clear"})
    assert (await client.receive_json())["success"]
    assert listed(entry) == {}


async def test_diagnostics_list_sizes_and_no_text(
    hass: HomeAssistant, entry: MockConfigEntry, create: CreateBanner
) -> None:
    await create(id="a", message="Secret words", title="Private title", timeout=0)
    found = await async_get_config_entry_diagnostics(hass, entry)
    history = found["message_history"]
    assert history["messages"] == 1 and history["log"] >= 1 and history["days"] == 30
    assert history["bytes"] > 0
    assert "Secret words" not in str(found) and "Private title" not in str(found)


def test_the_recent_messages_round_trip_in_order() -> None:
    recent = RecentMessages(10)
    recent.seen("a", {"title": "A", "message": "one", "created_at": "2026-12-01T10:00:00+00:00"})
    recent.seen("b", {"title": "B", "message": "two", "created_at": "2026-12-01T11:00:00+00:00"})
    recent.ended("a", "2026-12-01T12:00:00+00:00", "cleared")
    recent.audiences("b", ["k1"])
    again = RecentMessages(10)
    again.load(recent.dump())
    assert again.listed() == recent.listed()


def test_the_activity_log_round_trips_and_rebuilds_the_hourly_count() -> None:
    log = ActivityLog(10)
    log.add(Activity("2026-12-01T10:30:00+00:00", "created", "a", "A", "warning", "banner"))
    log.add(Activity("2026-12-01T10:40:00+00:00", "cleared", "a", "A", "warning", "cleared"))
    again = ActivityLog(10)
    again.load(log.dump())
    assert again.latest() == log.latest()
    now = log._created[0][0] + 60
    assert again.created_histogram(now)["total"] == 1


def test_loading_skips_unreadable_entries_and_does_not_report_a_change() -> None:
    changes: list[int] = []
    recent = RecentMessages(10)
    recent.changed = lambda: changes.append(1)
    recent.load([{"id": "a", "created_at": "2026-12-01T10:00:00+00:00"}, {"id": 4}, "x", None])
    assert [m["id"] for m in recent.listed()] == ["a"]
    assert changes == []
