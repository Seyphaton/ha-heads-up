"""Heads Up: dismissible dashboard banners created by actions."""

from __future__ import annotations

import secrets

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from .binary_sensor import audience_entity_ids, notify_audiences_changed
from .const import (
    DOMAIN,
    OPT_HISTORY_DAYS,
    OPT_INBOX_RETENTION_MONTHS,
    OPT_INSTALL_TOKEN,
    OPT_RECENT_MESSAGES,
    OPT_TRACE_ENTRIES,
    SIGNAL_POLICIES,
)
from .frontend import async_add_card, async_register_card_path, async_remove_card
from .hub.channels.inbox import InboxChannel
from .hub.channels.mail import MailChannel
from .hub.channels.persistent import PersistentChannel
from .hub.channels.popup import PopupChannel
from .hub.channels.push import PushChannel
from .hub.channels.speak import SpeakChannel
from .hub.engine import HubEngine
from .hub.issues import clear_policy_issues, sync_policy_issues
from .hub.ledger import remove_ledger
from .hub.migration import async_migrate_entry as migrate_entry
from .hub.panel import async_remove_own_panel, async_sync_panel
from .hub.panel import wanted as panel_wanted
from .hub.rename import follow_renames
from .manager import BannerManager
from .sensor import group_entity_ids
from .services import async_describe_channels, async_setup_services
from .storage import banner_store, inbox_store, stats_store, trace_store
from .switch import policy_entity_ids
from .websocket import async_setup_websocket

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.SWITCH]

type HeadsUpConfigEntry = ConfigEntry[BannerManager]


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await migrate_entry(hass, entry)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    async_setup_services(hass)
    async_setup_websocket(hass)
    await async_register_card_path(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HeadsUpConfigEntry) -> bool:
    if not entry.options.get(OPT_INSTALL_TOKEN):
        # Generated once; part of push tags so two servers never clear each other's pushes (D-080).
        hass.config_entries.async_update_entry(
            entry, options={**entry.options, OPT_INSTALL_TOKEN: secrets.token_hex(3)}
        )
    manager = BannerManager(hass, entry.options)
    # The engine listens before the load, so the silent transitions of startup reach it.
    _start_hub(hass, entry, manager)
    await manager.async_load()
    manager.sync_rules(entry.subentries, silent=True)
    if manager.hub is not None:
        await manager.hub.async_start(set(manager.banners) | set(manager.rules))
    entry.runtime_data = manager
    # Runs at once when Home Assistant is already up (HA_API_NOTES).
    entry.async_on_unload(async_at_started(hass, manager.async_ready))
    follow_renames(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_entry_updated))
    if manager.hub is not None:
        sync_policy_issues(hass, manager.hub)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await async_describe_channels(hass, manager.hub)
    await async_add_card(hass)
    await async_sync_panel(hass, panel_wanted(manager.options))
    return True


def _start_hub(hass: HomeAssistant, entry: HeadsUpConfigEntry, manager: BannerManager) -> None:
    """Create the engine. The hub is always on (D-139)."""
    if manager.hub is not None:
        return
    hub = HubEngine(
        hass,
        manager.options,
        lambda work, name: entry.async_create_background_task(hass, work, name),
    )
    manager.hub = hub
    hub.lookup = lambda message_id: manager.banners.get(message_id) or manager.rules.get(message_id)
    hub.create_message = manager.create
    hub.visibility_changed = manager.refresh
    hub.resolver.sync(entry.subentries)
    hub.policies.sync(entry.subentries)
    hub.sync_identity(entry.subentries)
    hub.resolver.audience_entities = lambda: audience_entity_ids(hass, entry)
    hub.resolver.group_entities = lambda: group_entity_ids(hass, entry)
    hub.policies.policy_entities = lambda: policy_entity_ids(hass, entry)
    hub.channels.register(PushChannel(hass, hub, manager))
    hub.channels.register(SpeakChannel(hass, manager))
    hub.channels.register(PopupChannel(hass, hub, manager))
    hub.channels.register(InboxChannel(hub, manager))
    hub.channels.register(PersistentChannel(hass))
    hub.channels.register(MailChannel(hass, hub, manager))
    hub.sync_channels(entry.subentries, manager)
    manager.subscribe_transitions(hub.on_transition)


async def _async_entry_updated(hass: HomeAssistant, entry: HeadsUpConfigEntry) -> None:
    # Options apply to banners created from now on; no reload needed (D-030). The listener
    # also runs when a rule subentry is added, changed or removed (HA_API_NOTES N-57).
    manager = entry.runtime_data
    manager.options.update(entry.options)
    if manager.hub is not None:
        manager.hub.trace.resize(manager.options[OPT_TRACE_ENTRIES])
        manager.hub.log.resize(manager.options[OPT_TRACE_ENTRIES])
        manager.hub.recent.resize(manager.options[OPT_RECENT_MESSAGES])
        manager.hub.set_history_days(int(manager.options[OPT_HISTORY_DAYS]))
        manager.hub.inbox.set_retention(int(manager.options[OPT_INBOX_RETENTION_MONTHS]))
        manager.hub.limiter.configure(manager.options)
        manager.hub.resolver.sync(entry.subentries)
        manager.hub.policies.sync(entry.subentries)
        manager.hub.sync_identity(entry.subentries)
        manager.hub.sync_channels(entry.subentries, manager)
        manager.hub.on_policies_changed()
        manager.hub.on_recipients_changed()
        sync_policy_issues(hass, manager.hub)
        notify_audiences_changed(hass)
        async_dispatcher_send(hass, SIGNAL_POLICIES)
    manager.sync_rules(entry.subentries)
    await async_describe_channels(hass, manager.hub)
    await async_sync_panel(hass, panel_wanted(manager.options))


async def async_unload_entry(hass: HomeAssistant, entry: HeadsUpConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        clear_policy_issues(hass)
        await async_remove_card(hass)
        async_remove_own_panel(hass)
        await async_describe_channels(hass, None)
        if entry.runtime_data.hub is not None:
            await entry.runtime_data.hub.async_unload()
        await entry.runtime_data.async_unload()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: HeadsUpConfigEntry) -> None:
    await banner_store(hass).async_remove()
    await remove_ledger(hass)
    await trace_store(hass).async_remove()
    await stats_store(hass).async_remove()
    await inbox_store(hass).async_remove()
