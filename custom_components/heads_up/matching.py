"""Which entities a multi-entity watch rule picks, and the IDs of its banners (DESIGN §33)."""

from __future__ import annotations

from collections.abc import Mapping
from fnmatch import fnmatchcase
from hashlib import sha1
from typing import Any, Final

from homeassistant.core import HomeAssistant, State, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, RULE_ID_PREFIX

# A rule with any of these watches several entities. All that are filled must match.
FILTER_KEYS: Final = ("entity_pattern", "labels", "areas", "device_classes")
MATCH_KEYS: Final = (*FILTER_KEYS, "exclude_entities")


def is_multi(data: Mapping[str, Any]) -> bool:
    return any(data.get(key) for key in FILTER_KEYS)


def rule_key(banner_id: str) -> str:
    """`rule_<subentry>` for a rule banner, whether it is one of several or not."""
    if not banner_id.startswith(RULE_ID_PREFIX):
        return banner_id
    return "_".join(banner_id.split("_")[:2])


def instance_id(hass: HomeAssistant, rule_id: str, entity_id: str) -> str:
    """The banner ID of one match. It follows the registry ID, so a rename keeps it, and it is
    short, because a push tag holds 64 bytes."""
    item = er.async_get(hass).async_get(entity_id)
    source = item.id if item is not None else entity_id
    return f"{rule_id}_{sha1(source.encode(), usedforsecurity=False).hexdigest()[:12]}"


def entity_name(hass: HomeAssistant, entity_id: str) -> str:
    state = hass.states.get(entity_id)
    if state is not None:
        return state.name
    item = er.async_get(hass).async_get(entity_id)
    return str((item and (item.name or item.original_name)) or entity_id)


def area_id_of(hass: HomeAssistant, entity_id: str) -> str | None:
    """The area of the entity, else of its device."""
    item = er.async_get(hass).async_get(entity_id)
    if item is None:
        return None
    if item.area_id:
        return item.area_id
    device = dr.async_get(hass).async_get(item.device_id) if item.device_id else None
    return device.area_id if device else None


def _device_class(item: er.RegistryEntry | None, state: State | None) -> str | None:
    if state is not None and (value := state.attributes.get("device_class")):
        return str(value)
    if item is None:
        return None
    return item.device_class or item.original_device_class


@callback
def match_entities(hass: HomeAssistant, spec: Mapping[str, Any]) -> list[str]:
    """The entity IDs the filters pick, ordered by name. Registry entries count even before
    their integration has loaded; disabled entities and our own never match."""
    if not is_multi(spec):
        return []
    registry = er.async_get(hass)
    devices = dr.async_get(hass)
    pattern = str(spec.get("entity_pattern") or "")
    labels = set(spec.get("labels") or ())
    areas = set(spec.get("areas") or ())
    classes = set(spec.get("device_classes") or ())
    excluded = set(spec.get("exclude_entities") or ())
    candidates = {state.entity_id for state in hass.states.async_all()}
    candidates |= set(registry.entities.keys())
    found = []
    for entity_id in candidates - excluded:
        if pattern and not fnmatchcase(entity_id, pattern):
            continue
        item = registry.async_get(entity_id)
        if item is not None and (item.disabled or item.platform == DOMAIN):
            continue
        device = devices.async_get(item.device_id) if item and item.device_id else None
        if labels:
            own = set(item.labels) if item else set()
            if not labels & (own | (set(device.labels) if device else set())):
                continue
        if areas and area_id_of(hass, entity_id) not in areas:
            continue
        if classes and _device_class(item, hass.states.get(entity_id)) not in classes:
            continue
        found.append(entity_id)
    return sorted(found, key=lambda e: (entity_name(hass, e).casefold(), e))
