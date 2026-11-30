"""Custom channels: channels the user adds and maps to a notify call (D-301).

A channel is a config subentry. Its ID, `custom_<name>`, is what calls, policies and stored
messages hold; the subentry title is the name shown. `target_mode` says where it sends: one
fixed destination, or one per person, which the person's recipient profile holds (D-304).
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant
from homeassistant.util import slugify

from ..const import (
    CHANNEL_SUBENTRY,
    CUSTOM_ID_PATTERN,
    CUSTOM_PERSON_PLACEHOLDERS,
    CUSTOM_PLACEHOLDERS,
    CUSTOM_PREFIX,
    CUSTOM_QUIET,
    CUSTOM_RATE_DEFAULT,
    CUSTOM_RATE_RANGE,
    CUSTOM_TARGET_KINDS,
    CUSTOM_TARGET_MODES,
    MAX_CUSTOM_TARGETS,
    MAX_MAIL_ADDRESS,
    MAX_MAIL_BODY,
    MAX_MAIL_SUBJECT,
    POLICY_CHANNELS,
)

_PLACEHOLDER = re.compile(r"\{(\w*)\}")


def is_custom(channel: str) -> bool:
    """Whether a channel name is that of a custom channel, existing or not."""
    return CUSTOM_ID_PATTERN.match(channel) is not None


def policy_channel(channel: str) -> bool:
    """Whether a policy can name this channel."""
    return channel in POLICY_CHANNELS or is_custom(channel)


@dataclass(frozen=True, slots=True)
class Destination:
    """Where one send goes: a notify entity, or a notify action with its target and data."""

    kind: str  # "entity" or "service"
    entity_id: str = ""
    service: str = ""
    target: tuple[str, ...] = ()
    data: Mapping[str, Any] = field(default_factory=dict)

    @property
    def text(self) -> str:
        return self.entity_id if self.kind == "entity" else f"notify.{self.service}"

    def missing(self, hass: HomeAssistant) -> bool:
        """Whether it does not exist now: no state, or no such action."""
        if self.kind == "entity":
            return hass.states.get(self.entity_id) is None
        return not hass.services.has_service("notify", self.service)


def own_destination(stored: Mapping[str, Any] | None) -> Destination | None:
    """The notify entity or action a profile holds for a person."""
    if not stored:
        return None
    if entity_id := str(stored.get("entity_id") or ""):
        return Destination("entity", entity_id=entity_id)
    if service := str(stored.get("service") or "").removeprefix("notify."):
        return Destination("service", service=service)
    return None


@dataclass(frozen=True, slots=True)
class CustomChannelConfig:
    channel_id: str
    name: str
    subentry_id: str = ""
    target_mode: str = "fixed"
    target_kind: str = "entity"
    entity_id: str = ""
    service: str = ""
    service_target: tuple[str, ...] = ()
    service_data: Mapping[str, Any] = field(default_factory=dict)
    title: str = ""
    message: str = ""
    quiet: str = "send"
    per_minute: int = CUSTOM_RATE_DEFAULT

    @property
    def per_person(self) -> bool:
        return self.target_mode != "fixed"

    @property
    def destination(self) -> str:
        """The channel's own notify call in a few words; empty when each person has their own."""
        if self.target_mode == "person_target":
            return ""
        return self.entity_id if self.target_kind == "entity" else f"notify.{self.service}"

    def destination_for(self, stored: Mapping[str, Any] | None = None) -> Destination | None:
        """Where a send goes. `stored` is what the person's profile holds for this channel;
        None when a channel per person has nothing to go on."""
        if self.target_mode == "fixed":
            if self.target_kind == "entity":
                return Destination("entity", entity_id=self.entity_id)
            return Destination(
                "service", service=self.service, target=self.service_target, data=self.service_data
            )
        if self.target_mode == "person_value":
            values = tuple(str(v) for v in (stored or {}).get("values") or ())
            if not values:
                return None
            return Destination(
                "service", service=self.service, target=values, data=self.service_data
            )
        own = own_destination(stored)
        if own is None or own.kind == "entity":
            return own
        return Destination("service", service=own.service, data=self.service_data)

    def missing(self, hass: HomeAssistant) -> bool:
        """Whether the channel's own destination does not exist now."""
        if self.target_mode == "person_target":
            return False
        if self.target_mode == "fixed" and self.target_kind == "entity":
            return hass.states.get(self.entity_id) is None
        return not hass.services.has_service("notify", self.service)


def config_from_data(
    name: str, subentry_id: str, data: Mapping[str, Any]
) -> CustomChannelConfig | None:
    """A stored channel, or None when it cannot work (damaged or written by hand)."""
    channel_id = str(data.get("channel_id") or "")
    mode = str(data.get("target_mode") or "fixed")
    if not is_custom(channel_id) or mode not in CUSTOM_TARGET_MODES:
        return None  # a later version's mode is not something to send from here
    kind = str(data.get("target_kind") or "entity")
    if mode == "person_value":
        kind = "service"
    if kind not in CUSTOM_TARGET_KINDS:
        return None
    entity_id = str(data.get("entity_id") or "")
    service = str(data.get("service") or "")
    if mode != "person_target" and not (entity_id if kind == "entity" else service):
        return None
    low, high = CUSTOM_RATE_RANGE
    return CustomChannelConfig(
        channel_id=channel_id,
        name=name,
        subentry_id=subentry_id,
        target_mode=mode,
        target_kind=kind,
        entity_id=entity_id,
        service=service,
        service_target=tuple(str(t) for t in data.get("service_target") or ()),
        service_data=dict(data.get("service_data") or {}),
        title=str(data.get("title") or ""),
        message=str(data.get("message") or ""),
        quiet="skip" if data.get("quiet") == "skip" else "send",
        per_minute=min(max(int(data.get("per_minute") or CUSTOM_RATE_DEFAULT), low), high),
    )


def configs(subentries: Iterable[ConfigSubentry]) -> list[CustomChannelConfig]:
    """The usable channels, in the order they were added; the first of an ID counts."""
    found: dict[str, CustomChannelConfig] = {}
    for sub in subentries:
        if sub.subentry_type != CHANNEL_SUBENTRY:
            continue
        config = config_from_data(sub.title, sub.subentry_id, sub.data)
        if config is not None:
            found.setdefault(config.channel_id, config)
    return list(found.values())


def suggested_id(name: str, taken: Collection[str]) -> str:
    """`custom_<name>`, numbered when taken."""
    # slugify returns "unknown" for a text with nothing to keep.
    base = CUSTOM_PREFIX + (slugify(name)[:36].strip("_") or "channel")
    candidate, number = base, 2
    while candidate in taken:
        candidate, number = f"{base}_{number}", number + 1
    return candidate


def short_name(channel_id: str) -> str:
    """The ID without its prefix, for a list that has no name for a channel (D-315)."""
    return channel_id.removeprefix(CUSTOM_PREFIX)


def full_id(value: str) -> str:
    """What a form wrote as the ID, with the prefix added when it was left out."""
    value = value.strip()
    return value if value.startswith(CUSTOM_PREFIX) else CUSTOM_PREFIX + value


def placeholders(mode: str) -> tuple[str, ...]:
    """What a template of a channel of this mode may use: a person only where there is one."""
    if mode == "fixed":
        return CUSTOM_PLACEHOLDERS
    return (*CUSTOM_PLACEHOLDERS, *CUSTOM_PERSON_PLACEHOLDERS)


def _template_error(template: str, limit: int, allowed: tuple[str, ...]) -> str | None:
    if len(template) > limit:
        return "custom_template_too_long"
    if any(name not in allowed for name in _PLACEHOLDER.findall(template)):
        return "custom_template_placeholder"
    return None


def check_values(values: Collection[Any]) -> bool:
    """`target` values within the limits."""
    return len(values) <= MAX_CUSTOM_TARGETS and all(
        len(str(v)) <= MAX_MAIL_ADDRESS for v in values
    )


def check(data: Mapping[str, Any], services: Collection[str]) -> dict[str, str]:
    """Errors of a channel form as translation keys, without the name and the ID."""
    errors: dict[str, str] = {}
    mode = str(data.get("target_mode") or "fixed")
    if mode not in CUSTOM_TARGET_MODES:
        return {"target_mode": "target_mode_unknown"}
    kind = "service" if mode == "person_value" else str(data.get("target_kind") or "entity")
    if mode != "person_target":
        if kind not in CUSTOM_TARGET_KINDS:
            errors["target_kind"] = "target_kind_unknown"
        elif kind == "entity":
            if not str(data.get("entity_id") or "").startswith("notify."):
                errors["entity_id"] = "notify_entity_required"
        else:
            service = str(data.get("service") or "").removeprefix("notify.")
            if not service:
                errors["service"] = "notify_service_required"
            elif service not in services:
                errors["service"] = "notify_service_unknown"
    targets = data.get("service_target") or []
    if mode == "fixed" and kind == "service" and not check_values(targets):
        errors["service_target"] = "service_target_too_long"
    if mode != "fixed" or kind == "service":
        extra = data.get("service_data")
        if extra and not isinstance(extra, Mapping):
            errors["service_data"] = "service_data_not_mapping"
    allowed = placeholders(mode)
    for key, limit in (("title", MAX_MAIL_SUBJECT), ("message", MAX_MAIL_BODY)):
        if code := _template_error(str(data.get(key) or ""), limit, allowed):
            errors[key] = code
    if (data.get("quiet") or "send") not in CUSTOM_QUIET:
        errors["quiet"] = "quiet_unknown"
    low, high = CUSTOM_RATE_RANGE
    rate = data.get("per_minute", CUSTOM_RATE_DEFAULT)
    if not isinstance(rate, int | float) or not low <= rate <= high or int(rate) != rate:
        errors["per_minute"] = "per_minute_range"
    return errors


def stored(data: Mapping[str, Any], channel_id: str) -> dict[str, Any]:
    """What is kept of a checked form: only the fields of the chosen mode and kind, optional
    ones only when set."""
    mode = str(data.get("target_mode") or "fixed")
    kind = "service" if mode == "person_value" else str(data.get("target_kind") or "entity")
    out: dict[str, Any] = {
        "channel_id": channel_id,
        "target_mode": mode,
        "quiet": str(data.get("quiet") or "send"),
        "per_minute": int(data.get("per_minute", CUSTOM_RATE_DEFAULT)),
    }
    if mode != "person_target":
        out["target_kind"] = kind
        if kind == "entity":
            out["entity_id"] = str(data["entity_id"])
        else:
            out["service"] = str(data["service"]).removeprefix("notify.")
    sent = data.get("service_target") if mode == "fixed" and kind == "service" else None
    if targets := [str(t).strip() for t in sent or [] if str(t).strip()]:
        out["service_target"] = targets
    if (mode != "fixed" or kind == "service") and (extra := data.get("service_data")):
        out["service_data"] = dict(extra)
    for key in ("title", "message"):
        if value := str(data.get(key) or "").strip():
            out[key] = value
    return out


def clean_target(value: Any) -> dict[str, Any] | None:
    """One entry of a profile's `custom_targets` in its stored form, or None when it is empty or
    not an entry."""
    if not isinstance(value, Mapping):
        return None
    if values := [str(v).strip() for v in value.get("values") or [] if str(v).strip()]:
        return {"values": values}
    if entity_id := str(value.get("entity_id") or "").strip():
        return {"entity_id": entity_id}
    if service := str(value.get("service") or "").strip().removeprefix("notify."):
        return {"service": service}
    return None


def check_target(config: CustomChannelConfig, value: Any, services: Collection[str]) -> str | None:
    """An error code for what a profile holds for a channel, or None. Empty is allowed."""
    if value in (None, {}, ""):
        return None
    entry = clean_target(value)
    if entry is None or not config.per_person:
        return "custom_target_invalid"
    if config.target_mode == "person_value":
        values = entry.get("values")
        return None if values and check_values(values) else "custom_target_invalid"
    if entity_id := entry.get("entity_id"):
        return None if entity_id.startswith("notify.") else "custom_target_invalid"
    if service := entry.get("service"):
        return None if service in services else "notify_service_unknown"
    return "custom_target_invalid"
