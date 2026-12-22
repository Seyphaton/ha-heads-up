"""Data for the panel's editors (D-119): what exists, who uses it, what can be chosen.

Saving goes through the integration's own subentry flows (the panel drives them over the REST
API of Home Assistant) and, for the channel settings, through `channels_set`. So the panel adds
no second copy of the validation.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar

from ..binary_sensor import audience_entity_ids
from ..const import (
    AUDIENCE_SUBENTRY,
    CHANNEL_SUBENTRY,
    DEFAULT_OPTIONS,
    GROUP_SUBENTRY,
    GROUP_SUFFIX,
    LIMITABLE_AUDIENCES,
    MAX_MAIL_ADDRESS,
    MAX_SEVERITY_LABEL,
    OPT_INBOX_ALL,
    OPT_INBOX_MESSAGES,
    OPT_INBOX_REMINDER_UNREAD,
    OPT_INBOX_RETENTION_MONTHS,
    OPT_MAIL_ADDRESS,
    OPT_MAIL_BODY,
    OPT_MAIL_SERVICE,
    OPT_MAIL_SUBJECT,
    OPT_POPUP_STYLES,
    OPT_PUSH_CHANNEL_ID,
    OPT_PUSH_LEVELS,
    OPT_PUSH_LOCKSCREEN,
    OPT_PUSH_PROGRESS_INTERVAL,
    OPT_PUSH_SEVERITY_LOOK,
    OPT_PUSH_STICKY,
    OPT_RATE_PER_DEVICE,
    OPT_RATE_TOTAL,
    OPT_SEVERITY_DISPLAY,
    OPT_SPEAK_COOLDOWN,
    OPT_SPEAK_LANGUAGE,
    OPT_SPEAK_MAX_LENGTH,
    OPT_SPEAK_RESTORE_VOLUME,
    OPT_SPEAK_SEVERITY_VOLUME,
    OPT_SPEAK_TTS_ENTITY,
    OPT_SPEAK_VOLUME_BANDS,
    POLICY_SUBENTRY,
    POPUP_STYLES,
    PROFILE_SUBENTRY,
    PUSH_LEVELS,
    PUSH_LOCKSCREEN,
    RULE_SUBENTRY,
    SEVERITIES,
)
from ..manager import BannerManager
from ..sensor import group_entity_id
from ..switch import policy_entity_id
from .audiences import BUILTINS, Audience
from .channels import mail
from .custom import config_from_data
from .identity import GROUP_PREFIX
from .policies.convert import OPT_CONVERSION_ITEMS
from .recipients import area_speakers, registrations, speaker_entities
from .resolver import Resolution


def speaker_names(hass: HomeAssistant) -> dict[str, str]:
    """Entity id to friendly name of every speaker, so a list can show what a person recognises."""
    names = {}
    for entity_id in speaker_entities(hass):
        state = hass.states.get(entity_id)
        names[entity_id] = (state.attributes.get("friendly_name") if state else None) or entity_id
    return names


def area_choices(hass: HomeAssistant) -> list[dict[str, str]]:
    return [{"id": a.id, "name": a.name} for a in ar.async_get(hass).async_list_areas()]


CHANNEL_KEYS = (
    OPT_SEVERITY_DISPLAY,
    OPT_PUSH_LEVELS,
    OPT_POPUP_STYLES,
    OPT_PUSH_LOCKSCREEN,
    OPT_PUSH_PROGRESS_INTERVAL,
    OPT_PUSH_SEVERITY_LOOK,
    OPT_PUSH_STICKY,
    OPT_PUSH_CHANNEL_ID,
    OPT_SPEAK_LANGUAGE,
    OPT_MAIL_SERVICE,
    OPT_MAIL_ADDRESS,
    OPT_MAIL_SUBJECT,
    OPT_MAIL_BODY,
    OPT_INBOX_RETENTION_MONTHS,
    OPT_INBOX_REMINDER_UNREAD,
    OPT_INBOX_ALL,
    OPT_INBOX_MESSAGES,
    OPT_SPEAK_MAX_LENGTH,
    OPT_SPEAK_COOLDOWN,
    OPT_SPEAK_TTS_ENTITY,
    OPT_SPEAK_RESTORE_VOLUME,
    OPT_SPEAK_SEVERITY_VOLUME,
    OPT_SPEAK_VOLUME_BANDS,
    OPT_RATE_PER_DEVICE,
    OPT_RATE_TOTAL,
)

# The numbers of the speech and push rows (D-276): the least and the most each may be.
CHANNEL_RANGES: dict[str, tuple[int, int]] = {
    OPT_SPEAK_MAX_LENGTH: (20, 1000),
    OPT_SPEAK_COOLDOWN: (0, 3600),
    OPT_RATE_PER_DEVICE: (1, 600),
    OPT_RATE_TOTAL: (1, 6000),
}


def tts_engine(hass: HomeAssistant, options: dict[str, Any]) -> str | None:
    """The engine the speak channel uses: the chosen one, else the only one there is."""
    if configured := options.get(OPT_SPEAK_TTS_ENTITY):
        return str(configured)
    engines = [s.entity_id for s in hass.states.async_all("tts")]
    return engines[0] if len(engines) == 1 else None


def notify_services(hass: HomeAssistant) -> list[str]:
    """Names of the notify services a mail channel can call."""
    return sorted(hass.services.async_services_for_domain("notify"))


def channel_settings(manager: BannerManager) -> dict[str, Any]:
    """The options of the Channels page, with their defaults filled in."""
    out: dict[str, Any] = {}
    for key in CHANNEL_KEYS:
        value = manager.options.get(key, DEFAULT_OPTIONS[key])
        out[key] = dict(value) if isinstance(value, dict) else value
    return out


_COLOR = re.compile(r"^(#[0-9a-fA-F]{3,8}|var\(--[a-z0-9-]+\)|[a-z]+|rgba?\([0-9., %]+\))$")
_ICON = re.compile(r"^mdi:[a-z0-9-]+$")


def _display_valid(value: Any) -> bool:
    """Label, icon and color per severity (D-222, D-223): a label of at most 30 characters, an
    `mdi:` icon and a CSS color or theme variable; each may be empty."""
    if not isinstance(value, dict) or set(value) - set(SEVERITIES):
        return False
    for shown in value.values():
        if not isinstance(shown, dict) or set(shown) - {"label", "icon", "color"}:
            return False
        label, icon, color = (str(shown.get(k) or "") for k in ("label", "icon", "color"))
        if len(label) > MAX_SEVERITY_LABEL or (icon and not _ICON.match(icon)):
            return False
        if color and not _COLOR.match(color):
            return False
    return True


def clean_display(value: dict[str, Any]) -> dict[str, dict[str, str]]:
    """Only what is set is stored, so an empty page stores nothing."""
    out: dict[str, dict[str, str]] = {}
    for severity, shown in value.items():
        kept = {k: str(v).strip() for k, v in shown.items() if str(v or "").strip()}
        if kept:
            out[severity] = kept
    return out


def check_channels(changes: dict[str, Any], hass: HomeAssistant | None = None) -> dict[str, str]:
    """Problems of a channel settings change, as {field: code}."""
    errors: dict[str, str] = {}
    service = changes.get(OPT_MAIL_SERVICE)
    if service and hass is not None and service not in notify_services(hass):
        errors[OPT_MAIL_SERVICE] = "mail_service_unknown"
    address = changes.get(OPT_MAIL_ADDRESS)
    if address is not None and len(address.strip()) > MAX_MAIL_ADDRESS:
        errors[OPT_MAIL_ADDRESS] = "mail_address_too_long"
    for key, check in ((OPT_MAIL_SUBJECT, mail.check_subject), (OPT_MAIL_BODY, mail.check_body)):
        if key in changes and (code := check(changes[key])) is not None:
            errors[key] = code
    if OPT_SEVERITY_DISPLAY in changes and not _display_valid(changes[OPT_SEVERITY_DISPLAY]):
        errors[OPT_SEVERITY_DISPLAY] = "severity_display_invalid"
    levels = changes.get(OPT_PUSH_LEVELS)
    if levels is not None and (
        set(levels) - set(SEVERITIES) or any(v not in PUSH_LEVELS for v in levels.values())
    ):
        errors[OPT_PUSH_LEVELS] = "level_unknown"
    styles = changes.get(OPT_POPUP_STYLES)
    if styles is not None and (
        set(styles) - set(SEVERITIES) or any(v not in POPUP_STYLES for v in styles.values())
    ):
        errors[OPT_POPUP_STYLES] = "style_unknown"
    if (lock := changes.get(OPT_PUSH_LOCKSCREEN)) is not None and lock not in PUSH_LOCKSCREEN:
        errors[OPT_PUSH_LOCKSCREEN] = "lockscreen_unknown"
    channel = changes.get(OPT_PUSH_CHANNEL_ID)
    if channel is not None and not (
        channel and len(channel) <= 40 and channel.replace("_", "").isalnum() and channel.islower()
    ):
        errors[OPT_PUSH_CHANNEL_ID] = "channel_id_invalid"
    return errors


def custom_channels(hass: HomeAssistant, hub: Any, subs: list[Any]) -> list[dict[str, Any]]:
    """The user's own channels, as the Channels page lists and edits them (D-301)."""
    out = []
    for sub in subs:
        if sub.subentry_type != CHANNEL_SUBENTRY:
            continue
        channel_id = str(sub.data.get("channel_id") or "")
        config = config_from_data(sub.title, sub.subentry_id, sub.data)
        out.append(
            {
                "channel_id": channel_id,
                "name": sub.title,
                "subentry_id": sub.subentry_id,
                "data": dict(sub.data),
                "destination": config.destination if config else "",
                "mode": config.target_mode if config else "fixed",
                "problem": "invalid"
                if config is None
                else ("missing" if config.missing(hass) else None),
                "used_by": [p.name for p in hub.policies.ordered() if channel_id in p.channels]
                if hub is not None
                else [],
            }
        )
    return out


def _left_out(found: Resolution, audience: Audience) -> list[dict[str, str]]:
    """Who an audience would name but cannot, with the reason, so the page can say why somebody
    is missing (D-316). Persons the admin left out are not missing."""
    return [
        {"person": s.who, "reason": s.reason}
        for s in found.skipped
        if s.who not in audience.exclude
    ]


async def editors(hass: HomeAssistant, manager: BannerManager, entry: Any) -> dict[str, Any]:
    hub = manager.hub
    subs = list(entry.subentries.values())

    def of(kind: str) -> list[Any]:
        return [s for s in subs if s.subentry_type == kind]

    usage: Callable[..., list[str]] = hub.policies.usage if hub is not None else (lambda *refs: [])
    audiences: list[dict[str, Any]] = []
    if hub is not None:
        for name, shipped in BUILTINS.items():
            audience = hub.resolver.builtin(shipped.key) or shipped
            now = await hub.resolver.members(audience, "warning")
            edit = hub.resolver.audience_edit(audience.key)
            audiences.append(
                {
                    "name": name,
                    "kind": audience.kind,
                    "builtin": True,
                    "enabled": audience.key not in hub.resolver.disabled_audiences(),
                    "subentry_id": None,
                    "data": {},
                    "edit": edit,
                    "edited": bool(edit["exclude"] or edit["limit"]),
                    "limitable": audience.kind in LIMITABLE_AUDIENCES,
                    "members": [r.key for r in now.recipients],
                    "left_out": _left_out(now, audience),
                    "used_by": usage(audience.key, name),
                    "key": audience.key,
                    "usage": hub.usage.of(audience.key),
                }
            )
        for sub in of(AUDIENCE_SUBENTRY):
            found = hub.resolver.audience(sub.subentry_id)
            members = await hub.resolver.members(found, "warning") if found else None
            audiences.append(
                {
                    "name": sub.title,
                    "kind": found.kind if found else "invalid",
                    "builtin": False,
                    "subentry_id": sub.subentry_id,
                    "data": dict(sub.data),
                    "members": [r.key for r in members.recipients] if members else [],
                    "left_out": _left_out(members, found) if members and found else [],
                    "used_by": usage(sub.subentry_id, sub.title),
                    "key": sub.subentry_id,
                    "usage": hub.usage.of(sub.subentry_id),
                }
            )
    ids = audience_entity_ids(hass, entry)
    for listed in audiences:
        listed["entity_id"] = ids.get(listed["name"])
    groups = [
        {
            "name": sub.title,
            "subentry_id": sub.subentry_id,
            "data": dict(sub.data),
            # A call names a group by its sensor, which a rename keeps (D-201).
            "call_name": group_entity_id(hass, entry, sub.subentry_id, sub.title),
            "speakers": sorted(
                {m for m in sub.data.get("members", []) if hass.states.get(m) is not None}
                | {s for a in sub.data.get("areas", []) for s in area_speakers(hass, a)}
            ),
            "used_by": usage(f"{GROUP_PREFIX}{sub.subentry_id}", f"{sub.title}{GROUP_SUFFIX}"),
        }
        for sub in of(GROUP_SUBENTRY)
    ]
    stored = {s.data.get("person"): s for s in of(PROFILE_SUBENTRY)}
    profiles = []
    persons = sorted(hass.states.async_all("person"), key=lambda s: s.entity_id)
    for state in persons:
        if hub is None:
            break
        profile = hub.resolver.profile(state.entity_id)
        sub = stored.get(state.entity_id)
        profiles.append(
            {
                "person": state.entity_id,
                "name": state.attributes.get("friendly_name") or state.entity_id,
                "user": bool(state.attributes.get("user_id")),
                "subentry_id": sub.subentry_id if sub else None,
                "customized": profile.customized,
                "primary": profile.primary,
                "enabled": profile.enabled,
                "channels": list(profile.channels),
                "mail_address": profile.mail_address,
                "custom_targets": {k: dict(v) for k, v in profile.custom_targets.items()},
                "shared_screen": profile.screen,
                "screen_zone": profile.screen_zone,
                "home_entity": profile.home_entity,
                "zone_entities": dict(profile.zone_entities),
                "devices": [
                    {
                        "device_id": d.device_id,
                        "name": d.name,
                        "service_found": d.service_found,
                        "source": d.source,
                    }
                    for d in profile.devices
                ],
                "removed": list(sub.data.get("removed_devices", [])) if sub else [],
            }
        )
    in_order = {p.subentry_id: n for n, p in enumerate(hub.policies.ordered())} if hub else {}
    policies = [
        {
            "name": s.title,
            "subentry_id": s.subentry_id,
            "data": dict(s.data),
            "entity_id": policy_entity_id(hass, entry, s.subentry_id, s.title),
        }
        for s in sorted(
            of(POLICY_SUBENTRY), key=lambda s: in_order.get(s.subentry_id, len(in_order))
        )
    ]
    rules = [
        {
            "name": s.title,
            "subentry_id": s.subentry_id,
            "data": dict(s.data),
            "showing": (counts := manager.rule_counts(f"rule_{s.subentry_id}"))[0] > 0,
            "shown": counts[0],
            "matched": counts[1],
            "summary": s.data.get("show") == "summary",
        }
        for s in of(RULE_SUBENTRY)
    ]
    known = (
        {c: hub.recipients.known(c) for c in ("banner", "push", "popup", "speak", "mail", "inbox")}
        if hub
        else {}
    )
    if hub:
        for channel in hub.channels.personal_ids():
            known[channel] = hub.recipients.known(channel)
        # The persons of the "people" target of a policy whose channels come from the call (D-181).
        known["people"] = hub.recipients.known("popup")
        # Speech is offered by key: a group and an area are not undone by a rename (D-199).
        known["speak"] = [value for value, _label in hub.resolver.speak_choices()]
    return {
        "entry_id": entry.entry_id,
        "custom_channels": custom_channels(hass, hub, subs),
        "audiences": audiences,
        "groups": groups,
        "profiles": profiles,
        "policies": policies,
        "rules": rules,
        # The check list after the 2.0 conversion (DESIGN §25.7).
        "conversion_items": list(entry.options.get(OPT_CONVERSION_ITEMS) or []),
        "channels": channel_settings(manager),
        "inbox": hub.inbox.info() if hub is not None else None,
        "choices": {
            "persons": [
                {"id": s.entity_id, "name": s.attributes.get("friendly_name") or s.entity_id}
                for s in persons
            ],
            "zones": [
                {"id": s.entity_id, "name": s.attributes.get("friendly_name") or s.entity_id}
                for s in hass.states.async_all("zone")
            ],
            "speakers": speaker_entities(hass),
            "speaker_names": speaker_names(hass),
            "areas": area_choices(hass),
            "registrations": [{"id": k, "name": v or k} for k, v in registrations(hass).items()],
            "audience_names": hub.audiences.names() if hub else [],
            "audience_choices": (
                [{"id": k, "name": n} for k, n in hub.resolver.audience_choices()] if hub else []
            ),
            "group_labels": (
                {f"{GROUP_PREFIX}{g.key}": g.name for g in hub.resolver.groups()} if hub else {}
            ),
            "recipients": known,
            "notify_services": notify_services(hass),
            "notify_entities": [
                {"id": s.entity_id, "name": s.attributes.get("friendly_name") or s.entity_id}
                for s in sorted(hass.states.async_all("notify"), key=lambda s: s.entity_id)
            ],
            # The engine speech uses, so the Channels page can offer its languages (N-108).
            "tts_engine": tts_engine(hass, manager.options),
        },
    }
