"""Custom channels: channels the user adds and maps to a notify call (D-301).

A channel is a config subentry. Its ID, `custom_<name>`, is what calls, policies and stored
messages hold; the subentry title is the name shown. Step one sends to one fixed destination;
`target_mode` leaves room for a destination per person.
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
    CUSTOM_PLACEHOLDERS,
    CUSTOM_PREFIX,
    CUSTOM_QUIET,
    CUSTOM_RATE_DEFAULT,
    CUSTOM_RATE_RANGE,
    CUSTOM_TARGET_KINDS,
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
    def destination(self) -> str:
        """The notify call in a few words, for lists and warnings."""
        return self.entity_id if self.target_kind == "entity" else f"notify.{self.service}"

    def missing(self, hass: HomeAssistant) -> bool:
        """Whether the destination does not exist now: no state, or no such action."""
        if self.target_kind == "entity":
            return hass.states.get(self.entity_id) is None
        return not hass.services.has_service("notify", self.service)


def config_from_data(
    name: str, subentry_id: str, data: Mapping[str, Any]
) -> CustomChannelConfig | None:
    """A stored channel, or None when it cannot work (damaged or written by hand)."""
    channel_id = str(data.get("channel_id") or "")
    kind = str(data.get("target_kind") or "entity")
    if not is_custom(channel_id) or kind not in CUSTOM_TARGET_KINDS:
        return None
    if data.get("target_mode", "fixed") != "fixed":
        return None  # a later version's destination per person: not something to send from here
    entity_id = str(data.get("entity_id") or "")
    service = str(data.get("service") or "")
    if not (entity_id if kind == "entity" else service):
        return None
    low, high = CUSTOM_RATE_RANGE
    return CustomChannelConfig(
        channel_id=channel_id,
        name=name,
        subentry_id=subentry_id,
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


def full_id(value: str) -> str:
    """What a form wrote as the ID, with the prefix added when it was left out."""
    value = value.strip()
    return value if value.startswith(CUSTOM_PREFIX) else CUSTOM_PREFIX + value


def _template_error(template: str, limit: int) -> str | None:
    if len(template) > limit:
        return "custom_template_too_long"
    if any(name not in CUSTOM_PLACEHOLDERS for name in _PLACEHOLDER.findall(template)):
        return "custom_template_placeholder"
    return None


def check(data: Mapping[str, Any], services: Collection[str]) -> dict[str, str]:
    """Errors of a channel form as translation keys, without the name and the ID."""
    errors: dict[str, str] = {}
    kind = data.get("target_kind") or "entity"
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
        if len(targets) > MAX_CUSTOM_TARGETS or any(
            len(str(t)) > MAX_MAIL_ADDRESS for t in targets
        ):
            errors["service_target"] = "service_target_too_long"
        extra = data.get("service_data")
        if extra and not isinstance(extra, Mapping):
            errors["service_data"] = "service_data_not_mapping"
    for key, limit in (("title", MAX_MAIL_SUBJECT), ("message", MAX_MAIL_BODY)):
        if code := _template_error(str(data.get(key) or ""), limit):
            errors[key] = code
    if (data.get("quiet") or "send") not in CUSTOM_QUIET:
        errors["quiet"] = "quiet_unknown"
    low, high = CUSTOM_RATE_RANGE
    rate = data.get("per_minute", CUSTOM_RATE_DEFAULT)
    if not isinstance(rate, int | float) or not low <= rate <= high or int(rate) != rate:
        errors["per_minute"] = "per_minute_range"
    return errors


def stored(data: Mapping[str, Any], channel_id: str) -> dict[str, Any]:
    """What is kept of a checked form: only the fields of the chosen kind, optional ones only
    when set."""
    kind = str(data.get("target_kind") or "entity")
    out: dict[str, Any] = {
        "channel_id": channel_id,
        "target_mode": "fixed",
        "target_kind": kind,
        "quiet": str(data.get("quiet") or "send"),
        "per_minute": int(data.get("per_minute", CUSTOM_RATE_DEFAULT)),
    }
    if kind == "entity":
        out["entity_id"] = str(data["entity_id"])
    else:
        out["service"] = str(data["service"]).removeprefix("notify.")
        if targets := [str(t).strip() for t in data.get("service_target") or [] if str(t).strip()]:
            out["service_target"] = targets
        if extra := data.get("service_data"):
            out["service_data"] = dict(extra)
    for key in ("title", "message"):
        if value := str(data.get(key) or "").strip():
            out[key] = value
    return out
