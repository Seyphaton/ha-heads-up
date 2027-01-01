"""What the panel's Overview and Messages pages show (D-118).

The server sends structured fields and no text: the panel words them in four languages. The
checks of "Needs attention" are pure functions over plain data, so each one has a test.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.auth.models import User
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from ..const import (
    AUDIENCE_SUBENTRY,
    BUILTIN_AUDIENCES,
    CHANNELS,
    GLOBAL_SNOOZE_KEY,
    HOLD_QUIET,
    OPT_ATTENTION_DISMISSED,
    OPT_DISABLE_ENDED_BUTTONS,
    OPT_MAIL_SERVICE,
    OPT_SPEAK_TTS_ENTITY,
    POLICY_SUBENTRY,
    POLICY_TYPES,
    PRESENCE_PEOPLE_CHANNELS,
    RULE_ID_PREFIX,
    RULE_SUBENTRY,
    SOURCE_PERSON,
    SOURCE_RULE,
    SOURCE_SUMMARY,
    TIMER_CHANNEL,
)
from ..manager import BannerManager
from ..matching import is_multi, rule_key
from .activity import ActivityLog
from .channels.speak import needs_tts_engine
from .custom import CustomChannelConfig, is_custom
from .ledger import State
from .policies import deliver, escalation, fallback, presence, quiet, reminder, summarize
from .policies.convert import can_overlap, covered
from .policies.matching import applies
from .policies.models import Policy, parse_policy, presence_channels
from .presence import UNKNOWN_STATES
from .recipients import area_speakers

_LOGGER = logging.getLogger(__name__)

MY_MESSAGES = 100  # the newest ones a user who is no administrator sees


def _check_band(data: dict[str, Any]) -> dict[str, str]:
    """A band entry that covers only some people must name them."""
    if data.get("covers") == "only" and not (
        data.get("covers_audiences") or data.get("covers_recipients")
    ):
        return {"covers_recipients": "target_required"}
    return {}


CHECKS = {
    "escalation": escalation.check,
    "reminder": reminder.check,
    "quiet_hours": quiet.check,
    "presence": presence.check,
    "away": presence.check,  # a 1.0 type key that was not converted yet
    "fallback": fallback.check,
    "summarize": summarize.check,
    "deliver": deliver.check,
    "get_through": _check_band,
}


@dataclass(frozen=True, slots=True)
class Attention:
    kind: str  # a stable code the panel words
    level: str  # error or warning
    subject: str  # the object: a rule, person, group, policy or device
    detail: str | None = None  # a reason code or a name
    page: str = ""  # the panel page that fixes it
    count: int | None = None  # how often, for a problem that repeats
    ref: str = ""  # the object's key when its name can change; a dismissal remembers it (D-199)

    @property
    def key(self) -> str:
        """What a dismissal remembers: the same problem on the same object."""
        return f"{self.kind}|{self.ref or self.subject}|{self.detail or ''}"

    def as_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "level": self.level,
            "subject": self.subject,
            "detail": self.detail,
            "page": self.page,
            "count": self.count,
            "key": self.key,
            # Warnings can be hidden; an error means something is broken and stays.
            "dismissible": self.level == "warning",
        }


# Needs attention: pure checks --------------------------------------------------------------


def check_rule_entities(
    rules: list[dict[str, Any]], states: Mapping[str, str | None]
) -> list[Attention]:
    """A rule that watches an entity that is unavailable, unknown or gone (error)."""
    found = []
    for rule in rules:
        entity = rule.get("entity_id")
        if not rule.get("enabled", True) or not entity:
            continue
        state = states.get(entity)
        if state is None or state in UNKNOWN_STATES:
            found.append(Attention("rule_entity", "error", rule["name"], entity, "rules"))
    return found


def _accepts_push(profile: dict[str, Any]) -> bool:
    if not profile.get("enabled", True):
        return False
    channels = profile.get("channels")
    return channels is None or "push" in channels


def check_devices(profiles: list[dict[str, Any]]) -> list[Attention]:
    """A device whose notify service Home Assistant does not have (error). A person who does not
    accept push is not checked: nothing is pushed to their devices."""
    return [
        Attention("device_service", "error", p["name"], d["name"] or d["device_id"], "recipients")
        for p in profiles
        if _accepts_push(p)
        for d in p["devices"]
        if not d["service_found"]
    ]


def check_people(profiles: list[dict[str, Any]]) -> list[Attention]:
    """A person with no usable device: push is skipped (warning). Not for a person whose profile
    does not accept push."""
    return [
        Attention(
            "person_no_device", "warning", p["name"], None, "recipients", ref=p.get("person", "")
        )
        for p in profiles
        if _accepts_push(p) and not any(d["service_found"] for d in p["devices"])
    ]


def check_groups(groups: list[dict[str, Any]]) -> list[Attention]:
    """A recipient group that reaches no speaker (error)."""
    return [
        Attention("group_empty", "error", g["name"], None, "recipients")
        for g in groups
        if not g["reachable"]
    ]


def check_policies(
    policies: list[dict[str, Any]],
) -> list[Attention]:
    """A policy with invalid data, or one that names an audience or group that is gone (error)."""
    found = []
    for policy in policies:
        if (reason := policy["invalid"]) is not None:
            found.append(Attention("policy_invalid", "error", policy["name"], reason, "policies"))
        elif (problem := policy["problem"]) is not None:
            kind = "policy_channel" if problem == "channel_missing" else "policy_target"
            found.append(Attention(kind, "error", policy["name"], problem, "policies"))
    return found


def check_quiet_entities(policies: list[Any], states: dict[str, str]) -> list[Attention]:
    """A Quiet hours policy whose entity is missing or unavailable is never quiet (warning)."""
    return [
        Attention(
            "quiet_entity_missing",
            "warning",
            p.name,
            p.quiet_entity,
            "policies",
            ref=p.key,
        )
        for p in policies
        if p.type == "quiet_hours"
        and p.enabled
        and p.quiet_entity
        and states.get(p.quiet_entity) in (None, "unavailable", "unknown")
    ]


FAILURE_WINDOW = timedelta(hours=24)


def check_failures(log: list[dict[str, Any]], now: datetime) -> list[Attention]:
    """Sends that failed in the last 24 hours, one item per channel and reason (warning).

    The log is memory only, so after a restart this starts empty. Skipped deliveries are
    choices (quiet hours, a limit) and are not counted here.
    """
    counts: dict[tuple[str, str], int] = {}
    for entry in log:
        if entry["kind"] != "failed":
            continue
        if now - dt_util.parse_datetime(entry["time"]) > FAILURE_WINDOW:  # type: ignore[operator]
            continue
        channel, _, reason = str(entry.get("detail") or "").partition("|")
        counts[(channel, reason or "unknown")] = counts.get((channel, reason or "unknown"), 0) + 1
    return [
        Attention("delivery_failed", "warning", channel, reason, "messages", count)
        for (channel, reason), count in sorted(counts.items())
    ]


def _which(policy: Policy) -> dict[str, list[str]]:
    return {"severities": sorted(policy.severities), "tags": sorted(policy.tags)}


def check_escalation_traps(
    policies: list[Policy], personal: Collection[str] = ()
) -> list[Attention]:
    """Setups where an escalation can be caught before any message runs into it (D-235 O3, O4):
    a Quiet hours policy that fits its messages without an Always-gets-through entry for
    everyone, or a Presence policy on one of its channels (Presence is never passed)."""
    live = [p for p in policies if p.enabled and p.apply == "auto"]
    band = [_which(p) for p in live if p.type == "get_through" and p.covers == "everyone"]
    found = []
    for esc in (p for p in live if p.type == "escalation"):
        for hold in live:
            if not can_overlap(_which(esc), _which(hold)):
                continue
            if hold.type == "quiet_hours" and (
                hold.holds_anyway or not band or not covered(_which(esc), band)
            ):
                found.append(
                    Attention("escalation_quiet", "warning", esc.name, hold.name, "policies")
                )
            elif hold.type == "presence" and (
                not esc.channels or set(esc.channels) & set(presence_channels(hold, personal))
            ):
                found.append(
                    Attention("escalation_presence", "warning", esc.name, hold.name, "policies")
                )
    return found


def check_presence_conflicts(
    policies: list[Policy], personal: Collection[str] = ()
) -> list[Attention]:
    """Two Presence policies that hold the same messages while a person is in and while they
    are not in the same zone: those messages never arrive (D-235 O6)."""
    live = [p for p in policies if p.enabled and p.apply == "auto" and p.type == "presence"]
    found = []
    for i, first in enumerate(live):
        for second in live[i + 1 :]:
            shared = set(presence_channels(first, personal)) & set(
                presence_channels(second, personal)
            )
            if (
                first.zone == second.zone
                and first.presence_when != second.presence_when
                and shared & {*PRESENCE_PEOPLE_CHANNELS, *personal}
                and can_overlap(_which(first), _which(second))
            ):
                found.append(
                    Attention("presence_conflict", "warning", first.name, second.name, "policies")
                )
    return found


def check_escalation_log(log: list[dict[str, Any]], now: datetime) -> list[Attention]:
    """Escalations that a hold caught or that reached nobody in the last 24 hours (O3, O4)."""
    counts: dict[tuple[str, str, str], int] = {}
    for entry in log:
        if entry["kind"] not in ("escalation_held", "escalation_unreached"):
            continue
        if now - dt_util.parse_datetime(entry["time"]) > FAILURE_WINDOW:  # type: ignore[operator]
            continue
        policy, _, reason = str(entry.get("detail") or "").partition("|")
        key = (entry["kind"], policy, reason)
        counts[key] = counts.get(key, 0) + 1
    return [
        Attention(kind, "warning", policy, reason or None, "messages", count)
        for (kind, policy, reason), count in sorted(counts.items())
    ]


def check_critical_escalation(policies: list[Policy]) -> list[Attention]:
    """No enabled escalation covers critical messages without a tag (warning)."""
    for policy in policies:
        if policy.enabled and policy.type == "escalation" and applies(policy, "critical", None):
            return []
    return [Attention("no_critical_escalation", "warning", "", None, "policies")]


# Collectors --------------------------------------------------------------------------------


def _rule_data(entry: Any) -> list[dict[str, Any]]:
    return [
        {"id": f"rule_{s.subentry_id}", "name": s.title, **dict(s.data)}
        for s in entry.subentries.values()
        if s.subentry_type == RULE_SUBENTRY
    ]


def check_references(policy_refs: list[tuple[str, str, str, str]], known: Any) -> list[Attention]:
    """A rule or a stored message that names a policy that no longer exists (error). Each item
    is (page, subject, ref of the owner, policy reference); `known(ref)` says whether it exists.
    Nothing is re-linked by name: a new policy with the old name is a different policy (D-199)."""
    found = []
    for page, subject, owner, ref in policy_refs:
        if ref in ("none", "automatic") or known(ref):
            continue
        shown = ref[len("name:") :] if ref.startswith("name:") else ref
        found.append(Attention("reference_missing", "error", subject, shown, page, ref=owner))
    return found


def check_custom_channels(
    channels: list[CustomChannelConfig], hass: HomeAssistant
) -> list[Attention]:
    """A custom channel whose notify entity or action does not exist (error)."""
    return [
        Attention(
            "channel_target_missing",
            "error",
            c.name,
            c.destination,
            "channels",
            ref=c.channel_id,
        )
        for c in channels
        if c.missing(hass)
    ]


def check_person_destinations(
    channels: list[CustomChannelConfig], profiles: list[dict[str, Any]], hass: HomeAssistant
) -> list[Attention]:
    """A person whose own notify entity or action for a channel does not exist (error)."""
    found = []
    for config in (c for c in channels if c.target_mode == "person_target"):
        for p in profiles:
            if not p["enabled"] or config.channel_id not in p["channels"]:
                continue
            destination = config.destination_for(p["targets"].get(config.channel_id))
            if destination is not None and destination.missing(hass):
                found.append(
                    Attention(
                        "channel_person_missing",
                        "error",
                        config.name,
                        p["name"],
                        "recipients",
                        ref=f"{config.channel_id}|{p['person']}",
                    )
                )
    return found


def check_mail_service(service: str, exists: bool) -> list[Attention]:
    """The notify service that sends mail is not registered (error): it was renamed or removed
    in the integration that provides it. Nothing here can repair another integration's name."""
    return [] if not service or exists else [Attention("mail_service_missing", "error", service)]


def check_speech_engine(
    player_spoken: bool, engines: list[str], configured: str
) -> list[Attention]:
    """Speech on a media player has no text-to-speech engine to use (error). Satellites announce
    by themselves and need none, so only a speaker group with a media player counts."""
    if not player_spoken:
        return []
    if configured:
        if configured in engines:
            return []
        return [Attention("speech_engine_missing", "error", configured, None, "general")]
    if len(engines) == 1:
        return []
    kind = "speech_engine_none" if not engines else "speech_engine_choose"
    return [Attention(kind, "error", ", ".join(engines), None, "general")]


def attention(hass: HomeAssistant, manager: BannerManager, entry: Any) -> list[dict[str, Any]]:
    hub = manager.hub
    states = {s.entity_id: s.state for s in hass.states.async_all()}
    found = check_rule_entities(_rule_data(entry), states)
    for rule in _rule_data(entry):
        if left_out := manager.rule_counts(rule["id"])[2]:
            found.append(
                Attention(
                    "rule_limit",
                    "warning",
                    rule["name"],
                    None,
                    "rules",
                    count=left_out,
                    ref=rule["id"],
                )
            )
    if hub is not None:
        profiles = []
        for state in sorted(hass.states.async_all("person"), key=lambda s: s.entity_id):
            profile = hub.resolver.profile(state.entity_id)
            profiles.append(
                {
                    "name": state.attributes.get("friendly_name") or state.entity_id,
                    "person": state.entity_id,
                    "enabled": profile.enabled,
                    "channels": list(profile.channels),
                    "targets": dict(profile.custom_targets),
                    "devices": [
                        {"name": d.name, "device_id": d.device_id, "service_found": d.service_found}
                        for d in profile.devices
                    ],
                }
            )
        found += check_devices(profiles) + check_people(profiles)
        groups = [
            {
                "name": g.name,
                "reachable": any(hass.states.get(m) is not None for m in g.members)
                or any(area_speakers(hass, a) for a in g.areas),
            }
            for g in hub.resolver.groups()
        ]
        found += check_groups(groups)
        player_spoken = any(
            needs_tts_engine(hass, m) and hass.states.get(m) is not None
            for g in hub.resolver.groups()
            for m in [*g.members, *(s for a in g.areas for s in area_speakers(hass, a))]
        )
        engines = sorted(s.entity_id for s in hass.states.async_all("tts"))
        found += check_speech_engine(
            player_spoken, engines, str(manager.options.get(OPT_SPEAK_TTS_ENTITY) or "")
        )
        found += check_policies(_policy_inputs(entry, hub))
        refs = [
            ("rules", s.title, f"rule_{s.subentry_id}", str(s.data["policy"]))
            for s in entry.subentries.values()
            if s.subentry_type == RULE_SUBENTRY and s.data.get("policy")
        ]
        for banner in manager.banners.values():
            policy = banner.policy if isinstance(banner.policy, list) else [banner.policy]
            refs += [("messages", banner.title or banner.id, banner.id, p) for p in policy if p]
        found += check_references(refs, lambda ref: hub.policies.get(ref) is not None)
        service = str(manager.options.get(OPT_MAIL_SERVICE) or "")
        found += check_mail_service(service, hass.services.has_service("notify", service))
        found += check_custom_channels(hub.channels.custom(), hass)
        found += check_person_destinations(hub.channels.custom(), profiles, hass)
        found += check_critical_escalation(hub.policies.all())
        found += check_quiet_entities(hub.policies.all(), states)
        found += check_failures(hub.log.latest(), dt_util.utcnow())
        found += check_escalation_log(hub.log.latest(), dt_util.utcnow())
        personal = hub.channels.personal_ids()
        found += check_escalation_traps(hub.policies.all(), personal)
        found += check_presence_conflicts(hub.policies.all(), personal)
    return [item.as_dict() for item in found]


def _policy_inputs(entry: Any, hub: Any) -> list[dict[str, Any]]:
    out = []
    for sub in entry.subentries.values():
        if sub.subentry_type != POLICY_SUBENTRY:
            continue
        data = dict(sub.data)
        kind = data.get("type")
        invalid = None
        if kind not in POLICY_TYPES:
            invalid = "unknown_type"
        else:
            errors = CHECKS[kind](data)
            invalid = next(iter(errors.values()), None)
        policy = parse_policy(sub)
        problem = hub.policy_problem(policy) if policy is not None and invalid is None else None
        if policy is not None and not (invalid or problem):
            problem = "channel_missing" if hub.channels.missing(policy.channels) else None
        out.append({"name": sub.title, "invalid": invalid, "problem": problem})
    return out


# Overview ----------------------------------------------------------------------------------


def _messages(manager: BannerManager) -> list[Any]:
    return [
        b
        for b in [*manager.banners.values(), *manager.rules.values()]
        if b.active and not manager.is_member(b.id)
    ]


def _policy_kind_name(hub: Any, key: str) -> tuple[str, str]:
    """The type and the current name of the policy a timer row holds; a deleted one keeps what
    the key shows (an ID is not a name, so its name is unknown)."""
    policy = hub.policies.by_key(key)
    if policy is not None:
        return policy.type, policy.name
    kind, _, name = key.partition(":")
    return (kind, name) if name else ("", "")


def _policy_label(hub: Any, key: str) -> str:
    return _policy_kind_name(hub, key)[1]


def message_states(manager: BannerManager, banner: Any) -> list[dict[str, Any]]:
    """Why a message is in the list: the states the Overview badges count."""
    hub = manager.hub
    states: list[dict[str, Any]] = []
    now = dt_util.utcnow()
    if hub is not None:
        held = hub.ledger.held.get(banner.id)
        if held is not None and not held.resolved:
            states.append({"state": "held", "policy": _policy_label(hub, held.policy)})
        for row in hub.ledger.timers(banner.id):
            kind, name = _policy_kind_name(hub, row.recipient)
            if kind == "escalation" and not banner.acknowledged_by:
                if row.state is State.PLANNED:
                    states.append(
                        {
                            "state": "escalating",
                            "phase": "pending",
                            "policy": name,
                            "due": row.due.isoformat() if row.due else None,
                        }
                    )
                elif row.state is State.SENT:
                    states.append({"state": "escalating", "phase": "sent", "policy": name})
            elif kind == "reminder" and row.state is State.PLANNED and not banner.acknowledged_by:
                states.append(
                    {
                        "state": "reminding",
                        "policy": name,
                        "due": row.due.isoformat() if row.due else None,
                        "count": row.count,
                    }
                )
    ends = [until for until in banner.snoozed_until.values() if until > now]
    if ends:
        states.append({"state": "snoozed", "until": max(ends).isoformat()})
    if banner.acknowledged_by:
        states.append({"state": "acknowledged", "count": len(banner.acknowledged_by)})
    return states


def rule_item(manager: BannerManager, rule: dict[str, Any]) -> dict[str, Any]:
    shown, matched, _ = manager.rule_counts(rule["id"])
    return {
        "id": rule["id"],
        "name": rule["name"],
        "enabled": rule.get("enabled", True),
        "showing": shown > 0,
        "multi": is_multi(rule),
        "summary": rule.get("show") == "summary",
        "shown": shown,
        "matched": matched,
        "severity": rule.get("severity", "warning"),
        "message": rule.get("message", ""),
        "entity_id": rule.get("entity_id"),
        "template": rule.get("template"),
        "operator": rule.get("operator", "equals"),
        "state": rule.get("state"),
        "attribute": rule.get("attribute"),
        "for": rule.get("for"),
    }


def shortcuts(entry: Any, manager: BannerManager) -> dict[str, Any]:
    """The numbers on the Overview's shortcut cards."""
    subs = list(entry.subentries.values())
    policies = [s for s in subs if s.subentry_type == POLICY_SUBENTRY]
    return {
        "channels": {
            "total": len(CHANNELS)
            + (len(manager.hub.channels.custom_ids()) if manager.hub is not None else 0),
            "mail": bool(manager.options.get(OPT_MAIL_SERVICE)),
        },
        "audiences": {
            "builtin": len(BUILTIN_AUDIENCES),
            "custom": sum(1 for s in subs if s.subentry_type == AUDIENCE_SUBENTRY),
        },
        "policies": {
            "total": len(policies),
            "enabled": sum(1 for s in policies if s.data.get("enabled", True)),
        },
    }


def _item(manager: BannerManager, banner: Any) -> dict[str, Any]:
    return {
        "id": banner.id,
        "title": banner.title,
        "message": banner.message,
        "severity": banner.severity,
        "source": banner.source,
        "states": message_states(manager, banner),
        "can_acknowledge": manager.can_acknowledge_any(banner),
        "can_clear": banner.id not in manager.rules,
        "snoozable": banner.snoozable,
    }


# The channels that reach a person, who can then dismiss what arrived there.
PERSON_CHANNELS = ("push", "popup", "inbox", "mail")


def _dismissed_by_all(manager: BannerManager, banner: Any) -> bool:
    """Everyone the message went to has dismissed it. A recipient whose user is not known cannot
    be matched to a dismissal, so the message counts as not dismissed."""
    if GLOBAL_SNOOZE_KEY in banner.dismissed_by:
        return True
    hub = manager.hub
    if hub is None or not banner.dismissed_by:
        return False
    recipients: set[str | None] = set()
    for row in hub.ledger.for_message(banner.id):
        # A dismissal takes the push back, so a cleared row is still a recipient.
        reaches = row.channel in PERSON_CHANNELS or (row.person and is_custom(row.channel))
        if not reaches or row.state in (State.SKIPPED, State.FAILED):
            continue
        person = row.person or (row.recipient if row.recipient.startswith("person.") else None)
        recipients.add(person)
    if banner.on_card:
        # A banner is for the people it names, else for everyone, and only a person with a user
        # sees it.
        people = banner.people or hub.resolver.enabled_people(
            [s.entity_id for s in manager.hass.states.async_all("person")]
        )
        recipients |= {p for p in people if hub.resolver.user_of_person(p)}
    # A shared screen does not have to dismiss, unless the message went to screens only (D-316).
    humans = {p for p in recipients if p is None or not hub.resolver.is_screen(p)}
    users = {hub.resolver.user_of_person(p) if p else None for p in humans or recipients}
    return bool(users) and users <= set(banner.dismissed_by)


def status(manager: BannerManager) -> dict[str, Any]:
    """The status card: active critical and warning messages nobody has acknowledged (D-244).
    One that offers no Acknowledge also leaves once everyone it went to dismissed it (D-299)."""
    items = [
        _item(manager, b)
        for b in _messages(manager)
        if b.severity in ("critical", "warning")
        and not b.acknowledged_by
        and (manager.can_acknowledge_any(b) or not _dismissed_by_all(manager, b))
    ]
    return {"count": len(items), "items": items}


def live_activities(manager: BannerManager) -> list[dict[str, Any]]:
    """Active messages with a progress bar (D-282). On a phone a Live Update or Live Activity of a
    push-only message has no button to end it, so the Overview lists each with Dismiss. They are
    not in `status`: a running job does not turn the page red. A watch rule message is left out
    because it cannot be cleared by hand."""
    return [
        {**_item(manager, b), "progress": b.progress_value}
        for b in manager.banners.values()
        # By the setting, not the value: an entity that is not loaded yet at startup leaves the
        # value empty until it changes, and the phone still shows the bar.
        if b.active and b.progress
    ]


def coming_up(manager: BannerManager) -> list[dict[str, Any]]:
    """What is about to happen, earliest first: escalations and reminders due, the next summary
    with the messages waiting for it, and the release of deliveries held by quiet hours. Each
    entry has a kind, a time and a count of messages (and the policy when one is named)."""
    hub = manager.hub
    if hub is None:
        return []
    groups: dict[tuple[str, str], dict[str, Any]] = {}

    def add(kind: str, policy: str, time: datetime | None, message_id: str) -> None:
        if time is None:
            return
        entry = groups.setdefault(
            (kind, policy),
            {"kind": kind, "policy": policy, "time": time, "ids": set()},
        )
        entry["time"] = min(entry["time"], time)
        entry["ids"].add(message_id)

    for banner in _messages(manager):
        if banner.acknowledged_by:
            continue
        for row in hub.ledger.timers(banner.id):
            kind, name = _policy_kind_name(hub, row.recipient)
            if kind in ("escalation", "reminder") and row.state is State.PLANNED:
                add(kind, name, row.due, banner.id)
    for held in hub.ledger.held.values():
        if held.resolved or held.summarized:
            continue
        policy = hub.policies.by_key(held.policy)
        due = hub._summary_due(policy) if policy is not None else None
        add("summary", policy.name if policy else "", due, held.message_id)
    for row in hub.ledger.rows.values():
        if row.state is State.HELD and row.hold == HOLD_QUIET:
            add("quiet_release", "", row.due, row.message_id)
    out = [
        {
            "kind": g["kind"],
            "policy": g["policy"],
            "time": g["time"].isoformat(),
            "count": len(g["ids"]),
        }
        for g in groups.values()
    ]
    return sorted(out, key=lambda e: (e["time"], e["kind"], e["policy"]))


CHANNEL_ORDER = ("banner", "push", "popup", "speak", "persistent", "mail")


def channel_order(hub: Any) -> list[str]:
    """The channels in the order lists name them, the custom ones last."""
    return [*CHANNEL_ORDER, *(hub.channels.custom_ids() if hub is not None else [])]


LAST_ACTIONS = 5
RESULT_KINDS = ("sent", "held", "skipped", "failed")
# Skips the user chose (D-250): a disabled recipient, a channel the profile does not take, popups
# switched off for the severity. They are no problem and no part of "who should have got it".
CHOICE_REASONS = frozenset({"recipient_disabled", "channel_not_accepted", "popup_off"})


def _person_of(logged: dict[str, Any]) -> str | None:
    """The person behind a trace entry: the phone's person, or the person it was addressed to."""
    if logged.get("person"):
        return str(logged["person"])
    recipient = logged.get("recipient") or ""
    return recipient if recipient.startswith("person.") else None


def reach(
    manager: BannerManager,
    latest: dict[tuple[str, str], dict[str, Any]],
    audience_keys: list[str],
) -> dict[str, Any]:
    """Who a message reached (D-250), per person, not per delivery. A person with two phones counts
    once and is reached when any delivery arrived. `reached`, `failed`, `held` and `not_reached`
    are first names; `excluded` lists skips the user chose, for the Message Log only."""
    hub = manager.hub
    per_person: dict[str, list[dict[str, Any]]] = {}
    for logged in latest.values():
        if (person := _person_of(logged)) is not None:
            per_person.setdefault(person, []).append(logged)

    def words(person: str) -> list[str]:
        state = manager.hass.states.get(person)
        return str(state.attributes.get("friendly_name") or "").split() if state else []

    firsts = [w[0] for p in per_person if (w := words(p))]

    def name(person: str) -> str:
        # The first name, or the full name when two people in the list share a first name.
        found = words(person)
        if not found:
            return person.removeprefix("person.").replace("_", " ").title()
        return found[0] if firsts.count(found[0]) < 2 else " ".join(found)

    out: dict[str, list[str]] = {
        "reached": [],
        "failed": [],
        "held": [],
        "not_reached": [],
        "excluded": [],
    }
    reasons: dict[str, str] = {}
    for person, rows in sorted(per_person.items(), key=lambda kv: name(kv[0]).lower()):
        results = {r["result"] for r in rows}
        if "sent" in results:
            bucket = "reached"
        elif "failed" in results:
            bucket = "failed"
        elif "held" in results or any(r["result"] == "skipped" and r.get("by") for r in rows):
            bucket = "held"
        elif all((r["reason"] or "") in CHOICE_REASONS for r in rows):
            bucket = "excluded"
        else:
            bucket = "not_reached"
        out[bucket].append(name(person))
        if bucket == "excluded":
            reasons[name(person)] = rows[0]["reason"] or ""
    audiences = []
    for key in audience_keys:
        found = hub.resolver.audience(key) if hub is not None else None
        if found is not None:
            audiences.append(found.name)
    return {**out, "audiences": audiences, "excluded_reasons": reasons}


def last_actions(
    manager: BannerManager, entry: Any, limit: int = LAST_ACTIONS
) -> list[dict[str, Any]]:
    """The newest messages as one row each (D-244): what it was, where it came from, what became
    of it. Built from the recent messages, the delivery trace and the log of last actions, so the
    Overview and the Message Log say the same."""
    hub = manager.hub
    if hub is None:
        return []
    titles = {
        f"{RULE_ID_PREFIX}{sub.subentry_id}": sub.title
        for sub in entry.subentries.values()
        if sub.subentry_type == RULE_SUBENTRY
    }
    escalated: dict[str, int] = {}
    reminded: dict[str, int] = {}
    for logged in hub.log.latest():
        if logged["kind"] == "escalation_sent":
            escalated[logged["message_id"]] = escalated.get(logged["message_id"], 0) + 1
        elif logged["kind"] == "reminder_sent":
            reminded[logged["message_id"]] = reminded.get(logged["message_id"], 0) + 1
    out = []
    for item in hub.recent.listed():
        if item.get("source") == SOURCE_SUMMARY:
            continue
        message_id = item["id"]
        created = dt_util.parse_datetime(item["created_at"])
        acknowledged = None
        latest: dict[tuple[str, str], dict[str, Any]] = {}
        seen = False  # any trace entry since the message appeared
        last_time = item.get("ended") or item["created_at"]
        # Oldest first, so the newest result of a recipient wins. Entries from before this
        # message appeared belong to an earlier appearance of the same ID and are ignored.
        for logged in reversed(hub.trace.entries(message_id)):
            when = dt_util.parse_datetime(logged["time"])
            if created is not None and when is not None and when < created:
                continue
            last_time = max(last_time, logged["time"])
            seen = True
            channel, result = logged["channel"], logged["result"]
            if channel == "" and result == "acknowledged" and acknowledged is None:
                seconds = int((when - created).total_seconds()) if created and when else None
                acknowledged = {
                    "by": manager._first_name(logged["recipient"] or "") or None,
                    "seconds": max(seconds, 0) if seconds is not None else None,
                }
            # An update that changed nothing is skipped as a duplicate: it is not a result to show.
            if (
                channel not in ("", TIMER_CHANNEL)
                and result in RESULT_KINDS
                and logged["reason"] != "duplicate"
            ):
                latest[(channel, logged["recipient"] or "")] = logged
        # One count per recipient on a channel, however often an update sent to it again.
        results: dict[str, int] = {}
        problems: dict[str, int] = {}
        failed_on: list[str] = []
        held_by: list[str] = []
        delivered: set[str] = set()
        for (channel, _recipient), logged in latest.items():
            result = logged["result"]
            if result == "sent":
                delivered.add(channel)
            results[result] = results.get(result, 0) + 1
            if (
                result in ("skipped", "failed")
                and logged["reason"]
                and logged["reason"] not in CHOICE_REASONS
            ):
                problems[logged["reason"]] = problems.get(logged["reason"], 0) + 1
            if result == "failed" and channel not in failed_on:
                failed_on.append(channel)
            if result == "held" and logged.get("by") and logged["by"] not in held_by:
                held_by.append(logged["by"])
        live = manager.banners.get(message_id) or manager.rules.get(message_id)
        if acknowledged is not None and live is not None and not live.acknowledged_by:
            acknowledged = None  # a rule that appeared again starts without an acknowledgement
        if item.get("ended"):
            state = "ended"
        elif live is not None and live.acknowledged_by:
            state = "acknowledged"
        else:
            state = "active"
        is_rule = item.get("source") == SOURCE_RULE
        out.append(
            {
                "id": message_id,
                "title": item.get("title"),
                "message": item.get("message"),
                "severity": item.get("severity"),
                "source": {
                    "kind": "rule" if is_rule else "action",
                    "name": titles.get(rule_key(message_id)),
                },
                "time": last_time,
                "state": state,
                "end_reason": item.get("reason"),
                "results": results,
                "problems": [
                    {"reason": reason, "count": count}
                    for reason, count in sorted(problems.items(), key=lambda kv: (-kv[1], kv[0]))
                ][:2],
                "failed_on": failed_on,
                "held_by": held_by,
                "channels": [c for c in channel_order(manager.hub) if c in delivered],
                "reach": reach(manager, latest, item.get("audiences", [])),
                "trace_complete": seen,
                "created_at": item["created_at"],
                "ended_at": item.get("ended"),
                "snoozed": live is not None
                and any(st["state"] == "snoozed" for st in message_states(manager, live)),
                "acknowledged": acknowledged,
                "escalated": escalated.get(message_id, 0),
                "reminded": reminded.get(message_id, 0),
            }
        )
    # Newest activity first: a message that was updated again moves up.
    out.sort(key=lambda row: row["time"], reverse=True)
    return out[:limit]


def _part(name: str, build: Callable[[], Any], fallback: Any) -> Any:
    """One part of the Overview. A fault in it is logged and the part is empty; the rest of the page
    still loads."""
    try:
        return build()
    except Exception:
        _LOGGER.exception("The Overview part %s could not be built", name)
        return fallback


def overview(hass: HomeAssistant, manager: BannerManager, entry: Any) -> dict[str, Any]:
    items = [_item(manager, b) for b in _messages(manager)]
    counts = {
        key: sum(1 for i in items if any(s["state"] == key for s in i["states"]))
        for key in ("escalating", "reminding", "snoozed", "held", "acknowledged")
    }
    rules = [rule_item(manager, r) for r in _rule_data(entry)]
    hub = manager.hub
    dismissed = set(entry.options.get(OPT_ATTENTION_DISMISSED, []))
    found = attention(hass, manager, entry)
    shown = [a for a in found if not (a["dismissible"] and a["key"] in dismissed)]
    hidden = len(found) - len(shown)
    return {
        "active": {"count": len(items), "counts": counts, "items": items},
        "rules": {
            "total": len(rules),
            "enabled": sum(1 for r in rules if r["enabled"]),
            "disabled": sum(1 for r in rules if not r["enabled"]),
            "showing": sum(1 for r in rules if r["showing"]),
            "items": rules,
        },
        "status": _part("status", lambda: status(manager), {"count": 0, "items": []}),
        "live_activities": _part("live_activities", lambda: live_activities(manager), []),
        "coming_up": _part("coming_up", lambda: coming_up(manager), []),
        "attention": shown,
        "attention_hidden": hidden,
        "shortcuts": shortcuts(entry, manager),
        "log": hub.log.latest(50) if hub is not None else [],
        "last_actions": _part("last_actions", lambda: last_actions(manager, entry), []),
        "activity": (hub.log if hub is not None else ActivityLog(1)).created_histogram(
            dt_util.utcnow().timestamp()
        ),
        "first_run": hub is not None and not hub.policies.all(),
    }


# Messages ----------------------------------------------------------------------------------


def _latest_results(
    hub: Any, message_id: str, created_at: str | None
) -> dict[tuple[str, str], dict[str, Any]]:
    """The newest delivery result of each recipient on each channel since the message appeared (the
    entries of an earlier appearance of the same ID are ignored; an update that changed nothing is
    no result)."""
    created = dt_util.parse_datetime(created_at) if created_at else None
    latest: dict[tuple[str, str], dict[str, Any]] = {}
    for logged in reversed(hub.trace.entries(message_id)):
        when = dt_util.parse_datetime(logged["time"])
        if created is not None and when is not None and when < created:
            continue
        if (
            logged["channel"] not in ("", TIMER_CHANNEL)
            and logged["result"] in RESULT_KINDS
            and logged["reason"] != "duplicate"
        ):
            latest[(logged["channel"], logged["recipient"] or "")] = logged
    return latest


def messages(manager: BannerManager) -> list[dict[str, Any]]:
    """The recent messages with their delivery results counted from the trace."""
    hub = manager.hub
    if hub is None:
        return []
    out = []
    for item in hub.recent.listed():
        counts: dict[str, int] = {}
        for entry in hub.trace.entries(item["id"]):
            if entry["result"] in ("sent", "held", "skipped", "failed"):
                counts[entry["result"]] = counts.get(entry["result"], 0) + 1
        live = manager.banners.get(item["id"]) or manager.rules.get(item["id"])
        latest = _latest_results(hub, item["id"], item.get("created_at"))
        out.append(
            {
                **item,
                "active": live is not None and live.active,
                "results": counts,
                "states": message_states(manager, live) if live is not None else [],
                # `channels` are the requested ones; these are the ones that arrived.
                "delivered_channels": [
                    c
                    for c in channel_order(hub)
                    if any(k[0] == c for k, v in latest.items() if v["result"] == "sent")
                ],
                "reach": reach(manager, latest, item.get("audiences", [])),
                "trace_complete": bool(latest)
                or any(e["channel"] == "" for e in hub.trace.entries(item["id"])),
            }
        )
    return out


def _received(manager: BannerManager, known: dict[str, Any], user: User) -> bool:
    """Whether this user got a message. Stored with the history, so it still answers after the
    message has ended."""
    hub = manager.hub
    if hub is None:
        return False
    viewers = known.get("viewers", [])
    if viewers is None or set(viewers) & set(hub.resolver.persons_of_user(user.id)):
        return True
    return hub.has_delivery(known["id"], user.id)


def _card(manager: BannerManager, member: dict[str, Any], user_id: str) -> dict[str, Any]:
    """One message as this user can see it now, with what they can do with it. A personal message
    shows its text to its recipient only (D-279). Snooze is not offered: a held message has no
    delivery that could come back when it ends."""
    hub = manager.hub
    assert hub is not None
    live = manager.rules.get(member["id"]) or manager.banners.get(member["id"])
    item: dict[str, Any] = {**member, "state": "resolved" if member["resolved"] else "gone"}
    # A personal message has named recipients, so `_targets` is its recipient.
    if live is None or (member["private"] and not manager._targets(live, user_id)):
        return item
    item["private"] = False
    data = manager._client(live, user_id)
    for key in (
        "title",
        "subtitle",
        "message",
        "severity",
        "severity_label",
        "severity_color",
        "icon",
        "color",
        "image",
        "progress_value",
        "tap_action",
    ):
        item[key] = data.get(key)
    if data["dismissed"]:
        item["state"] = "dismissed"
    elif not live.active:
        item["state"] = "resolved"
    elif live.acknowledged_by:
        item["state"] = "acknowledged"
    else:
        item["state"] = "open"
    may = manager._may_act(live, user_id)
    ended = manager.options.get(OPT_DISABLE_ENDED_BUTTONS, True) and item["state"] != "open"
    item["actions"] = [
        {"key": a["key"], "label": a["label"], "destructive": a.get("destructive") is True}
        for a in (live.actions if may and not ended else [])
    ]
    item["ack"] = may and item["state"] == "open" and hub.ack_applies(live)
    item["dismissible"] = may and live.dismissible and item["state"] in ("open", "acknowledged")
    return item


def summary_items(manager: BannerManager, message_id: str, user: User) -> dict[str, Any] | None:
    """The messages of a summary as they are now, one by one (D-335). Administrators see every
    summary, as in the Message Log; others only one they got (D-338)."""
    hub = manager.hub
    if hub is None:
        return None
    known = next((m for m in hub.recent.listed() if m["id"] == message_id), None)
    if known is None or "members" not in known:
        return None
    if not user.is_admin and not _received(manager, known, user):
        return None
    items = [_card(manager, member, user.id) for member in known["members"]]
    return {"sent_at": known["created_at"], "items": items}


def _own(manager: BannerManager, user: User) -> list[dict[str, Any]]:
    """The listed messages this user got, the newest first, as cards."""
    hub = manager.hub
    if hub is None:
        return []
    out = []
    for known in hub.recent.listed():
        if not _received(manager, known, user):
            continue
        member = {
            "id": known["id"],
            "sent_at": known["created_at"],
            "title": known.get("title"),
            "message": known.get("message", ""),
            "severity": known.get("severity"),
            "resolved": bool(known.get("ended")),
            "private": known.get("source") == SOURCE_PERSON,
        }
        card = _card(manager, member, user.id)
        card["summary"] = "members" in known
        out.append(card)
    return sorted(out, key=lambda c: c["sent_at"], reverse=True)


def my_messages(manager: BannerManager, user: User) -> dict[str, Any]:
    return {"items": _own(manager, user)[:MY_MESSAGES]}


def my_overview(manager: BannerManager, user: User, period: str) -> dict[str, Any]:
    """The Overview of a user who is no administrator (D-338): their own open warnings, and the
    activity numbers of the household, which are counts without names or texts."""
    status = [
        c
        for c in _own(manager, user)
        if c["severity"] in ("critical", "warning") and c["state"] == "open"
    ]
    hub = manager.hub
    stats: dict[str, Any] = hub.stats.read(period) if hub is not None else {}
    return {
        "status": {"count": len(status), "items": status},
        "numbers": stats.get("numbers", {}),
    }


def _trace_entry(manager: BannerManager, hub: Any, entry: dict[str, Any]) -> dict[str, Any]:
    """A trace entry for the panel. A timer entry names its policy and type; a press of a person
    (`channel` empty) names the person, not the user ID the acknowledgement stores."""
    if entry["channel"] == TIMER_CHANNEL:
        kind, name = _policy_kind_name(hub, entry["recipient"] or "")
        return {**entry, "timer": {"type": kind, "policy": name}}
    if not entry["channel"]:
        who = entry["recipient"] or ""
        if entry["result"] == "acknowledged":
            who = manager._first_name(who) or ""
        return {**entry, "who": who}
    return entry


def trace(hass: HomeAssistant, manager: BannerManager, message_id: str) -> dict[str, Any] | None:
    """The delivery trace of one message: entries, deliveries, timers, acknowledgements."""
    hub = manager.hub
    if hub is None:
        return None
    live = manager.banners.get(message_id) or manager.rules.get(message_id)
    known = next((m for m in hub.recent.listed() if m["id"] == message_id), None)
    if live is None and known is None:
        return None
    latest = _latest_results(hub, message_id, known["created_at"] if known else None)
    return {
        "id": message_id,
        "message": known,
        "reach": reach(manager, latest, (known or {}).get("audiences", [])),
        "entries": [_trace_entry(manager, hub, e) for e in hub.trace.entries(message_id)],
        "deliveries": [
            {
                "channel": r.channel,
                "recipient": r.recipient,
                "state": r.state.value,
                "person": r.person,
                "due": r.due.isoformat() if r.due else None,
                "hold": r.hold,
            }
            for r in hub.ledger.for_message(message_id)
        ],
        "timers": [
            {
                "type": _policy_kind_name(hub, r.recipient)[0],
                "policy": _policy_kind_name(hub, r.recipient)[1],
                "state": r.state.value,
                "due": r.due.isoformat() if r.due else None,
                "count": r.count,
            }
            for r in hub.ledger.timers(message_id)
        ],
        "acknowledged_by": [
            name
            for user in (live.acknowledged_by if live else [])
            if (name := manager._first_name(user))
        ],
        "acknowledged_count": len(live.acknowledged_by) if live else 0,
        "held": hub.is_held(message_id),
    }


# Audiences ---------------------------------------------------------------------------------


async def audiences(hass: HomeAssistant, hub: Any) -> dict[str, Any]:
    """The six built-in audiences with who is in each now (and why), the people with a home mark,
    and for Last to leave and First home the time it happened (the tour's step 3)."""
    resolver = hub.resolver
    disabled = resolver.disabled_audiences()
    people = [
        {
            "person": s.entity_id,
            "name": s.attributes.get("friendly_name") or s.entity_id,
            "home": resolver.at_home(s.entity_id) is True,
        }
        for s in sorted(hass.states.async_all("person"), key=lambda s: s.entity_id)
    ]
    times = {
        "last_to_leave": resolver.presence.last_to_leave_at,
        "first_home": resolver.presence.first_home_at,
    }
    out = []
    for key in BUILTIN_AUDIENCES.values():
        # A switched-off audience is listed, so the tour can say so; it still resolves here.
        audience = resolver.builtin(key)
        if audience is None:
            continue
        found = await resolver.members(audience, "warning")
        at = times.get(key)
        out.append(
            {
                "key": key,
                "enabled": key not in disabled,
                "members": [{"person": r.key, "reason": r.reason} for r in found.recipients],
                "skipped": [{"person": s.who, "reason": s.reason} for s in found.skipped],
                "at": at.isoformat() if at else None,
            }
        )
    return {"people": people, "audiences": out}


# Activity ----------------------------------------------------------------------------------

TOP_SOURCES = 8


def stats(manager: BannerManager, entry: Any, period: str) -> dict[str, Any]:
    """The Activity card: buckets, the four numbers, the weekday matrix and the top sources. A
    source that is a rule is named by the rule's current title; a deleted rule has no name."""
    hub = manager.hub
    if hub is None:
        return {"period": period, "buckets": [], "numbers": {}, "matrix": None, "sources": []}
    result = hub.stats.read(period)
    titles = {
        f"{RULE_ID_PREFIX}{sub.subentry_id}": sub.title
        for sub in entry.subentries.values()
        if sub.subentry_type == RULE_SUBENTRY
    }
    result["sources"] = [
        {
            "key": key,
            "kind": "rule" if key.startswith(RULE_ID_PREFIX) else key.partition(":")[0],
            "name": titles.get(key)
            if key.startswith(RULE_ID_PREFIX)
            else key.partition(":")[2] or None,
            "count": count,
        }
        for key, count in result["sources"][:TOP_SOURCES]
    ]
    result["info"] = hub.stats.info()
    return result
