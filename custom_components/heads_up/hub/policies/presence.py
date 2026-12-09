"""Presence: hold or drop a delivery by where people are (D-212, was Away, D-081).

Push, popup, mail, inbox and a custom channel with a destination for each person are checked per
recipient: "the recipient is (not) in the zone". Speech and a custom channel with one destination
are checked for the household: "nobody / somebody of an audience is in the zone" (D-319). Then
the delivery is held until that changes, or dropped. Unknown presence is sent at once (fail
safe, D-080), the banner is never held and a reminder is never held. "Home" may come from a
person's home entity (D-220), and any other zone from an entity on the person's recipient
profile (D-229); without one, the person state counts.

A 1.0 Away policy reads as Presence with its 1.0 behaviour: push, popup and mail, the recipient
not in Home, hold, and the delivery dropped when the wait ends. Unlike 1.0 Away, a recipient named
in the call is held too (D-232).
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.util import dt as dt_util

from ...const import (
    AFTER_WAIT,
    CHANNEL_BANNER,
    HOLD_AWAY,
    HOME_ZONE,
    PRESENCE_CHANNELS,
    PRESENCE_PEOPLE_CHANNELS,
    PRESENCE_THEN,
    PRESENCE_WHEN,
    PRESENCE_WHO,
)
from ..custom import is_custom
from . import clock
from .chain import Hold, Skip, Step
from .models import Policy, presence_channels

if TYPE_CHECKING:
    from . import PolicyBook


def check(data: dict[str, Any]) -> dict[str, str]:
    errors: dict[str, str] = {}
    if int(data.get("max_wait") or 0) < 0:
        errors["max_wait"] = "wait_invalid"
    chosen = data.get("channels") or []
    if any(c not in PRESENCE_CHANNELS and not is_custom(c) for c in chosen):
        errors["channels"] = "channel_unknown"
    zone = str(data.get("zone") or HOME_ZONE)
    if not zone.startswith("zone."):
        errors["zone"] = "zone_invalid"
    for key, allowed in (
        ("presence_when", PRESENCE_WHEN),
        ("household_who", PRESENCE_WHO),
        ("presence_then", PRESENCE_THEN),
        ("after_wait", AFTER_WAIT),
    ):
        if data.get(key) and data[key] not in allowed:
            errors[key] = "choice_invalid"
    return errors


class PresenceStage:
    """Presence in the precedence chain (the place of Away)."""

    name = "presence"

    def __init__(
        self,
        policies: PolicyBook,
        where: Callable[[str, str], bool | None],
        fixed: Callable[[str, str], bool],
        household: Callable[[str], list[str]] = lambda audience: [],
        personal: Callable[[], list[str]] = list,
    ) -> None:
        self._policies = policies
        self._where = where
        self._fixed = fixed
        self._household = household
        self._personal = personal

    def _household_channel(self, channel: str) -> bool:
        """Speech and a custom channel with one destination have no recipient to check."""
        return channel == "speak" or (is_custom(channel) and channel not in self._personal())

    def _inside(self, person: str, zone: str) -> bool | None:
        if not self._fixed(person, zone) and (known := clock.home(person, zone)) is not None:
            return known  # the checker's "who is home"
        return self._where(person, zone)

    def _can_end(self, policy: Policy, step: Step) -> bool:
        """Whether what a hold waits for can ever happen. A fixed place never changes (D-316)."""
        person = step.target.person
        if not self._household_channel(step.channel):
            return person is None or not self._fixed(person, policy.zone)
        household = self._household(policy.household_audience)
        if policy.household_who == "somebody":  # held while somebody is there
            return not any(
                self._fixed(p, policy.zone) and self._inside(p, policy.zone) for p in household
            )
        return any(not self._fixed(p, policy.zone) for p in household)  # held while nobody is

    def applies(self, policy: Policy, step: Step) -> bool | None:
        """Whether the policy's condition holds for this delivery; None: not for it or unknown."""
        channel = step.channel
        personal = self._personal()
        if channel not in presence_channels(policy, personal):
            return None
        if channel in PRESENCE_PEOPLE_CHANNELS or channel in personal:
            person = step.target.person
            # Named recipients count as audience members do (D-232; 1.0 Away skipped them).
            if person is None:
                return None
            inside = self._inside(person, policy.zone)
            if inside is None:
                return None
            return not inside if policy.presence_when == "not_in" else inside
        if self._household_channel(channel):
            known = [
                inside
                for person in self._household(policy.household_audience)
                if (inside := self._inside(person, policy.zone)) is not None
            ]
            if not known:
                return None  # nobody's presence is known: speak (fail safe)
            somebody = any(known)
            return not somebody if policy.household_who == "nobody" else somebody
        return None

    def apply(self, step: Step) -> Step | Skip | Hold:
        if step.channel == CHANNEL_BANNER or step.origin == "reminder":
            return step
        for policy in self._policies.for_message(step.banner):
            if policy.type != "presence":
                continue
            if not self.applies(policy, step):
                continue
            if policy.presence_then == "drop":
                return Skip("presence", policy.name)
            until = (
                dt_util.utcnow() + timedelta(minutes=policy.max_wait) if policy.max_wait else None
            )
            if until is None and not self._can_end(policy, step):
                continue
            return Hold("presence", HOLD_AWAY, until, policy.name)
        return step
