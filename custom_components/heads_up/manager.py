"""In-memory banner state, persistence, timers, events and subscriber fan-out (DESIGN §5-§6).

All mutating methods are synchronous callbacks: no await between read and write, so
parallel action calls cannot interleave (DESIGN §3, Concurrency).
"""

from __future__ import annotations

import logging
import secrets
import time
from collections.abc import Callable, Iterator, Mapping
from copy import deepcopy
from datetime import datetime, timedelta
from functools import partial
from itertools import chain
from typing import Any

from homeassistant.config_entries import ConfigSubentry
from homeassistant.const import MATCH_ALL, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import (
    CALLBACK_TYPE,
    Event,
    EventStateChangedData,
    HomeAssistant,
    State,
    callback,
)
from homeassistant.exceptions import ServiceValidationError, TemplateError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import (
    TrackTemplate,
    TrackTemplateResult,
    TrackTemplateResultInfo,
    async_call_later,
    async_track_point_in_utc_time,
    async_track_state_added_domain,
    async_track_state_change_event,
    async_track_state_removed_domain,
    async_track_template_result,
)
from homeassistant.helpers.template import Template, result_as_boolean
from homeassistant.util import dt as dt_util

from .conditions import DEFAULT_OPERATOR, NO_STATE_OPERATORS, check_state, due_at, matches
from .const import (
    BANNER_NOBODY,
    CHANNEL_BANNER,
    DEFAULT_OPTIONS,
    DEFAULT_SEVERITY,
    DOMAIN,
    EVENT_ACTION,
    EVENT_CLEARED,
    EVENT_CREATED,
    EVENT_DISMISSED,
    EVENT_EXPIRED,
    EVENT_SNOOZED,
    EVENT_UNSNOOZED,
    EVENT_UPDATED,
    GLOBAL_SNOOZE_KEY,
    MAX_CUSTOM_SNOOZE_SECONDS,
    MAX_RULE_BANNERS,
    MIN_SNOOZE_SECONDS,
    OPT_DEFAULT_DISMISS_SCOPE,
    OPT_DEFAULT_SNOOZABLE,
    OPT_DEFAULT_SNOOZE_OPTIONS,
    OPT_DEFAULT_SNOOZE_SCOPE,
    OPT_DEFAULT_TIMEOUT,
    OPT_DISABLE_ENDED_BUTTONS,
    OPT_EVICT,
    OPT_MAX_BANNERS,
    OPT_PUSH_PROGRESS_INTERVAL,
    OPT_QUICK_SNOOZE,
    OPT_RATE_PER_DEVICE,
    OPT_SEVERITY_DISPLAY,
    RULE_ID_PREFIX,
    RULE_SUBENTRY,
    RULE_TAG,
    SAVE_DELAY,
    SEVERITIES,
    SHOW_SUMMARY,
    SOURCE_ACTION,
    SOURCE_RULE,
    SUMMARY_KEY,
    SUMMARY_NAMES,
    UNSNOOZE_ENDED,
    UNSNOOZE_USER,
)
from .hub.engine import HubEngine
from .hub.rename import rewrite
from .hub.transitions import BannerTransition, Kind, Reason, TransitionListener
from .matching import (
    MATCH_KEYS,
    area_id_of,
    entity_name,
    instance_id,
    is_multi,
    match_entities,
    rule_key,
)
from .models import Banner
from .progress import percent
from .storage import banner_store

_LOGGER = logging.getLogger(__name__)
_NO_STATE = {STATE_UNAVAILABLE, STATE_UNKNOWN}


def _stored_waits(raw: Any) -> dict[str, dict[str, Any]]:
    """The `for` waits of the store. A damaged entry is dropped: its wait starts again."""
    waits: dict[str, dict[str, Any]] = {}
    for key, item in raw.items() if isinstance(raw, dict) else []:
        since = dt_util.parse_datetime(str(item.get("since"))) if isinstance(item, dict) else None
        if since is not None and since.tzinfo and isinstance(item.get("condition"), dict):
            waits[key] = {
                "since": since,
                "condition": item["condition"],
                "done": item.get("done") is True,
            }
    return waits


def _progress_entity(banner: Banner) -> str | None:
    """The entity a progress bar follows by itself, if it does (D-263)."""
    progress = banner.progress
    if not progress or not progress.get("auto_update", True):
        return None
    return str(progress["entity_id"]) if "entity_id" in progress else None


# `reason` values of the bus events mapped to transition reasons.
_REASONS = {
    "action": Reason.CLEARED,
    "condition": Reason.CONDITION,
    "admin": Reason.ADMIN,
    "clear_all": Reason.CLEAR_ALL,
    "evicted": Reason.EVICTED,
    "rule": Reason.RULE,
    Reason.EXPIRED: Reason.EXPIRED,
    Reason.DISMISSED_GLOBAL: Reason.DISMISSED_GLOBAL,
}


class HeadsUpError(Exception):
    """Error with a WebSocket error code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class BannerManager:
    def __init__(self, hass: HomeAssistant, options: Mapping[str, Any]) -> None:
        self.hass = hass
        self.options: dict[str, Any] = {**DEFAULT_OPTIONS, **options}
        self.banners: dict[str, Banner] = {}
        # Watch rules as virtual banners; never stored (DESIGN §17).
        self.rules: dict[str, Banner] = {}
        # The hub engine while the hub is on (set by setup); None when it is switched off.
        self.hub: HubEngine | None = None
        self._rule_sources: dict[str, dict[str, Any]] = {}
        # Multi-entity rules (DESIGN §33): the banners that are one of several (ID to entity),
        # those the limit holds back, the stored dismissals, and the registry listeners.
        self._multi: dict[str, str] = {}
        # Rules that show one summary banner (D-329): the summary rule IDs, the hidden per-entity
        # members they are built from, and the entities each summary has counted (stored).
        self._summaries: set[str] = set()
        self._members: set[str] = set()
        self._matched: dict[str, list[str]] = {}
        self._syncing = False
        self._sync_silent = False
        self._capped: set[str] = set()
        self._dismissed: dict[str, list[str]] = {}
        self._subentries: Mapping[str, ConfigSubentry] = {}
        self._member_unsubs: list[CALLBACK_TYPE] = []
        self._member_timer: CALLBACK_TYPE | None = None
        # Entities a rule's message template reads, so state changes re-render it (D-063).
        self._rule_template_entities: dict[str, set[str]] = {}
        self._store = banner_store(hass)
        self._timers: dict[str, CALLBACK_TYPE] = {}
        self._listeners: list[Callable[[], None]] = []
        # Typed transitions for the hub engine, apart from `_listeners` (DESIGN §23.11).
        self._transition_listeners: list[TransitionListener] = []
        # True while loading: transitions are flagged silent.
        self._silent = False
        self.tracked_entities: set[str] = set()
        self._untrack: CALLBACK_TYPE | None = None
        # Pending `for` waits and template trackers, by banner or rule ID (DESIGN §19).
        self._for_timers: dict[str, CALLBACK_TYPE] = {}
        # When each `for` wait started, stored so a restart continues it (D-323). `_restored`
        # holds the stored ones until the condition has a real value again; `_due` those that
        # ran out before setup was done.
        self._waits: dict[str, dict[str, Any]] = {}
        self._restored: dict[str, dict[str, Any]] = {}
        self._due: set[str] = set()
        self._ready = False
        self._template_trackers: dict[str, TrackTemplateResultInfo] = {}
        # `older_than` turns true with no state change: one timer per banner (D-326).
        self._age_timers: dict[str, CALLBACK_TYPE] = {}
        # One timer per snooze, by (banner ID, user ID or GLOBAL_SNOOZE_KEY) (DESIGN §21).
        self._snooze_timers: dict[tuple[str, str], CALLBACK_TYPE] = {}
        # Progress pushes go out at most every PROGRESS_INTERVAL seconds per message (D-256).
        self._progress_timers: dict[str, CALLBACK_TYPE] = {}
        self._progress_last: dict[str, float] = {}

    async def async_load(self) -> None:
        self._silent = True
        try:
            await self._load()
        finally:
            self._silent = False

    async def _load(self) -> None:
        data = await self._store.async_load() or {}
        now = dt_util.utcnow()
        dropped = False
        self._restored = _stored_waits(data.get("waits"))
        stored = data.get("dismissed")
        self._dismissed = {
            key: [str(user) for user in users]
            for key, users in (stored.items() if isinstance(stored, dict) else [])
            if isinstance(users, list)
        }
        matched = data.get("matched")
        self._matched = {
            key: [str(entity) for entity in entities]
            for key, entities in (matched.items() if isinstance(matched, dict) else [])
            if isinstance(entities, list)
        }
        maps = self.hub.identity if self.hub is not None else None
        for raw in data.get("banners", []):
            try:
                if maps is not None and isinstance(raw, dict):
                    # Names written by earlier versions become keys (D-200); saved below.
                    renamed = maps.banner(raw)
                    dropped |= renamed != raw
                    raw = renamed
                banner = Banner.from_dict(raw)
            except (TypeError, KeyError, ValueError, AttributeError) as err:
                # One damaged entry must not take the other banners or the integration down.
                banner_id = raw.get("id") if isinstance(raw, dict) else None
                _LOGGER.error("Skipping unreadable banner %r in storage: %s", banner_id, err)
                dropped = True
                continue
            if banner.expires_at is not None and banner.expires_at <= now:
                # Expired while HA was down (D-023).
                self._fire(EVENT_EXPIRED, banner)
                self._emit(Kind.HIDDEN, banner, Reason.EXPIRED)
                dropped = True
                continue
            banner.progress_value = self._percent(banner.progress)
            self.banners[banner.id] = banner
            self._schedule(banner)
            dropped |= self._restore_snoozes(banner, now)
        # Conditions may have changed while not loaded. Entities that are not loaded yet
        # evaluate to None and keep their stored result (D-006).
        for banner in list(self.banners.values()):
            if banner.condition is not None:
                self._track_template(banner)
                dropped |= self._apply_condition(banner)
        self._refresh_tracking()
        if dropped:
            self._save()

    def rename_entity(self, old: str, new: str) -> int:
        """An entity ID changed in Home Assistant: stored messages follow it (D-201)."""
        changed = 0
        # A running wait follows too, or the next restart would not recognise its condition.
        for wait in [*self._waits.values(), *self._restored.values()]:
            wait["condition"] = rewrite(wait["condition"], old, new)
        for banner in self.banners.values():
            before = (banner.people, banner.targets, banner.condition)
            banner.people = [new if p == old else p for p in banner.people]
            banner.targets = rewrite(banner.targets, old, new)
            banner.condition = rewrite(banner.condition, old, new)
            if before != (banner.people, banner.targets, banner.condition):
                changed += 1
        if changed:
            self._refresh_tracking()
            self._save()
        return changed

    async def async_unload(self) -> None:
        for cancel in self._timers.values():
            cancel()
        self._timers.clear()
        for cancel in self._snooze_timers.values():
            cancel()
        self._snooze_timers.clear()
        for cancel in self._progress_timers.values():
            cancel()
        self._progress_timers.clear()
        # Timers only: the start times are saved below and continue at the next load.
        for cancel in self._for_timers.values():
            cancel()
        self._for_timers.clear()
        self._due.clear()
        for cancel in self._age_timers.values():
            cancel()
        self._age_timers.clear()
        self._watch_members(False)
        self._multi.clear()
        self._summaries.clear()
        self._members.clear()
        self._capped.clear()
        for banner_id in list(self._template_trackers):
            self._untrack_template(banner_id)
        self._listeners.clear()
        self._transition_listeners.clear()
        self.rules.clear()
        self._rule_sources.clear()
        self._rule_template_entities.clear()
        if self._untrack:
            self._untrack()
            self._untrack = None
        self.tracked_entities = set()
        await self._store.async_save(self._data())

    # Mutations -------------------------------------------------------------------------

    @callback
    def create(self, data: Mapping[str, Any]) -> dict[str, Any]:
        now = dt_util.utcnow()
        banner_id = data.get("id") or self._new_id()
        existing = self.banners.get(banner_id)
        condition: dict[str, Any] | None = data.get("condition")
        met: bool | None = None
        waits = False
        if condition is not None:
            if "entity_id" in condition and self.hass.states.get(condition["entity_id"]) is None:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="entity_not_found",
                    translation_placeholders={"entity_id": condition["entity_id"]},
                )
            met = self._evaluate(condition)
            # A true result waits `for` seconds before it counts (D-066).
            waits = met is True and bool(condition.get("for"))
            if waits:
                met = False

        self._forget_wait(banner_id)
        self._untrack_template(banner_id)
        result: dict[str, Any] = {"id": banner_id, "status": "updated" if existing else "created"}
        if condition is not None and met is not True:
            result["status"] = "waiting"
        if existing is None and len(self.banners) >= self.options[OPT_MAX_BANNERS]:
            result["evicted"] = self._evict_one()

        timeout: timedelta | None = data.get("timeout")
        if timeout is None:
            timeout = timedelta(seconds=self.options[OPT_DEFAULT_TIMEOUT])
        was_active = existing.active if existing else False
        self._cancel_snoozes(banner_id)  # an upsert starts from no snoozes, like dismissals (D-010)
        dismissible = data.get("dismissible", True)
        banner = Banner(
            id=banner_id,
            message=data["message"],
            title=data.get("title"),
            severity=data.get("severity", DEFAULT_SEVERITY),
            icon=data.get("icon"),
            dismissible=dismissible,
            dismiss_scope=data.get("dismiss_scope") or self.options[OPT_DEFAULT_DISMISS_SCOPE],
            snoozable=dismissible and data.get("snoozable", self.options[OPT_DEFAULT_SNOOZABLE]),
            snooze_scope=data.get("snooze_scope") or self.options[OPT_DEFAULT_SNOOZE_SCOPE],
            snooze_options=list(
                data.get("snooze_options") or self.options[OPT_DEFAULT_SNOOZE_OPTIONS]
            ),
            snooze_custom=bool(data.get("snooze_custom")),
            tag=data.get("tag"),
            tap_action=data.get("tap_action"),
            image=data.get("image"),
            color=data.get("color"),
            icon_url=data.get("icon_url"),
            subtitle=data.get("subtitle"),
            progress=dict(data["progress"]) if data.get("progress") else None,
            progress_value=self._percent(data.get("progress")),
            actions=[dict(a) for a in data.get("actions", [])],
            condition=condition,
            mode=data.get("mode", "once"),
            people=list(data.get("people", [])),
            condition_met=met,
            ever_met=met is True,
            created_at=existing.created_at if existing else now,
            updated_at=now,
            expires_at=now + timeout if timeout > timedelta(0) else None,
            channels=list(data.get("channels") or [CHANNEL_BANNER]),
            targets={k: dict(v) for k, v in data.get("targets", {}).items()},
            policy=data.get("policy"),
            tts_message=data.get("tts_message"),
            volume=data.get("volume"),
            mail_subject=data.get("mail_subject"),
            mail_body=data.get("mail_body"),
            source=data.get("source", SOURCE_ACTION),
            sender=data.get("sender"),
            # Kept across an update with the same severity; a new severity starts again (D-081).
            acknowledged_by=(
                list(existing.acknowledged_by)
                if existing and existing.severity == data.get("severity", DEFAULT_SEVERITY)
                else []
            ),
        )
        self.banners[banner_id] = banner
        self._schedule(banner)
        if waits:
            self._start_wait(banner)
        self._arm_age(banner)
        self._track_template(banner)
        self._fire(EVENT_UPDATED if existing else EVENT_CREATED, banner, severity=banner.severity)
        if existing is None:
            self._emit(Kind.APPEARED, banner)
        else:
            # An update that shows the message is its appearance, not an update as well:
            # both transitions deliver, so it would go out twice (D-311).
            shows = banner.active and not was_active
            if not shows:
                self._emit(Kind.UPDATED, banner)
            if existing.severity != banner.severity:
                self._emit(Kind.SEVERITY_CHANGED, banner)
            if shows:
                self._emit(Kind.BECAME_VISIBLE, banner)
        self._changed()
        return result

    @callback
    def clear(
        self,
        banner_id: str | None = None,
        tag: str | None = None,
        all_channels: bool = False,
        severities: list[str] | None = None,
        channels: list[str] | None = None,
    ) -> int:
        """Remove messages that match every filter given; no filter matches every message.

        `clear_banner` leaves messages without the banner channel alone (`all_channels` false);
        `clear_notifications` removes any message (D-108, D-158). `channels` selects messages the
        call sent on at least one of those channels. Rule banners are never touched.
        """
        matches = [
            b
            for b in self.banners.values()
            if (banner_id is None or b.id == banner_id)
            and (tag is None or b.tag == tag)
            and (not severities or b.severity in severities)
            and (not channels or any(c in b.channels for c in channels))
            and (all_channels or b.on_card)
        ]
        for banner in matches:
            self._remove(banner.id, EVENT_CLEARED, reason="action")
        if matches:
            self._changed()
        return len(matches)

    @callback
    def clear_all(self) -> int:
        count = len(self.banners)
        for banner_id in list(self.banners):
            self._remove(banner_id, EVENT_CLEARED, reason="clear_all")
        if count:
            self._changed()
        return count

    @callback
    def dismiss(self, banner_id: str, user_id: str) -> None:
        self._dismiss_one(banner_id, user_id)
        self._changed()

    @callback
    def dismiss_many(self, banner_ids: list[str], user_id: str) -> tuple[int, int]:
        """Dismiss for one user; unknown, non-dismissible, untargeted banners are skipped (D-156).

        Subscribers get one update for the whole batch.
        """
        dismissed = 0
        for banner_id in dict.fromkeys(banner_ids):
            try:
                self._dismiss_one(banner_id, user_id)
            except HeadsUpError:
                continue
            dismissed += 1
        if dismissed:
            self._changed()
        return dismissed, len(dict.fromkeys(banner_ids)) - dismissed

    def _dismiss_one(self, banner_id: str, user_id: str) -> None:
        banner = self.rules.get(banner_id) or self._get(banner_id)
        self._require_target(banner, user_id)
        if not banner.dismissible:
            raise HeadsUpError("not_dismissible", f"Banner {banner_id} is not dismissible")
        self._dismiss(banner, user_id)
        if (banner_id in self._multi or banner_id in self._summaries) and banner.dismissed_by:
            self._dismissed[banner_id] = list(banner.dismissed_by)

    def _dismiss(self, banner: Banner, user_id: str) -> None:
        banner_id = banner.id
        if banner.dismiss_scope == "global" and banner_id in self.rules:
            # A rule banner cannot be removed: it stays hidden for everyone until its condition
            # turns false, like a per-user dismissal (D-056, D-073).
            if GLOBAL_SNOOZE_KEY not in banner.dismissed_by:
                banner.dismissed_by.append(GLOBAL_SNOOZE_KEY)
                self._fire(EVENT_DISMISSED, banner, scope="global", user_id=user_id)
                self._emit(Kind.HIDDEN, banner, Reason.DISMISSED, user_id)
        elif banner.dismiss_scope == "global":
            self._remove(banner_id, EVENT_DISMISSED, scope="global", user_id=user_id)
        elif user_id not in banner.dismissed_by:
            banner.dismissed_by.append(user_id)
            self._fire(EVENT_DISMISSED, banner, scope="user", user_id=user_id)
            self._emit(Kind.HIDDEN, banner, Reason.DISMISSED, user_id)

    @callback
    def press(self, banner_id: str, user_id: str, key: str, channel: str = "banner") -> None:
        """A viewer pressed a banner button: fire the event, then dismiss if the button says so.
        `channel` says where it was pressed: banner, popup or push (D-195)."""
        banner = self.rules.get(banner_id) or self._get(banner_id)
        button = next((a for a in banner.actions if a["key"] == key), None)
        if button is None:
            raise HeadsUpError("unknown_action", f"Banner {banner_id} has no button {key}")
        if not self._may_act(banner, user_id):
            raise HeadsUpError("not_found", f"Banner {banner_id} not found")
        if self.options.get(OPT_DISABLE_ENDED_BUTTONS, True) and self._ended(banner, user_id):
            raise HeadsUpError("message_ended", f"Banner {banner_id} has ended")
        persons = self.hub.resolver.persons_of_user(user_id) if self.hub is not None else []
        self._fire(
            EVENT_ACTION,
            banner,
            key=key,
            user_id=user_id,
            person=persons[0] if persons else None,
            channel=channel,
        )
        if button["dismiss"]:
            self._dismiss_one(banner_id, user_id)
            self._changed()

    def _ended(self, banner: Banner, user_id: str) -> bool:
        """A message whose buttons no longer act (D-125): dismissed for this user or for all,
        acknowledged by anyone, or its condition is not true. A snooze does not end it."""
        return (
            user_id in banner.dismissed_by
            or GLOBAL_SNOOZE_KEY in banner.dismissed_by
            or bool(banner.acknowledged_by)
            or not banner.active
        )

    @property
    def quick_snooze_seconds(self) -> int:
        """The one snooze time of the push and popup buttons (D-142)."""
        return int(self.options[OPT_QUICK_SNOOZE]) * 60

    @callback
    def snooze(self, banner_id: str, user_id: str, seconds: int) -> None:
        banner = self.rules.get(banner_id) or self._get(banner_id)
        self._require_target(banner, user_id)
        if not banner.snoozable:
            raise HeadsUpError("not_snoozable", f"Banner {banner_id} cannot be snoozed")
        if (
            seconds not in banner.snooze_options
            and seconds != self.quick_snooze_seconds
            and not self._custom_snooze_allowed(banner, seconds)
        ):
            raise HeadsUpError(
                "invalid_snooze", f"{seconds} s is not a choice of banner {banner_id}"
            )
        key = GLOBAL_SNOOZE_KEY if banner.snooze_scope == "global" else user_id
        until = dt_util.utcnow() + timedelta(seconds=seconds)
        banner.snoozed_until[key] = until
        self._schedule_snooze(banner.id, key, until)
        self._fire(
            EVENT_SNOOZED,
            banner,
            scope=banner.snooze_scope,
            user_id=user_id,
            until=until.isoformat(),
        )
        self._emit(Kind.SNOOZED, banner, user_id=user_id)
        self._changed()

    @staticmethod
    def _custom_snooze_allowed(banner: Banner, seconds: int) -> bool:
        """A duration the viewer chose: at least a minute, at most 24 hours and not past the
        end of the message (D-219)."""
        if not banner.snooze_custom or seconds < MIN_SNOOZE_SECONDS:
            return False
        limit = MAX_CUSTOM_SNOOZE_SECONDS
        if banner.expires_at is not None:
            left = (banner.expires_at - dt_util.utcnow()).total_seconds()
            limit = min(limit, max(int(left), MIN_SNOOZE_SECONDS))
        return seconds <= limit

    @callback
    def acknowledge(self, banner_id: str, user_id: str, *, any_message: bool = False) -> None:
        """Someone saw it: escalations and reminders stop for everyone (D-081). The banner stays.

        `any_message` lets an administrator acknowledge from the panel a message that is not
        addressed to them (D-204).
        """
        banner = self.rules.get(banner_id) or self._get(banner_id)
        if not any_message and not self._may_act(banner, user_id):
            raise HeadsUpError("not_found", f"Banner {banner_id} not found")
        if user_id in banner.acknowledged_by:
            return
        banner.acknowledged_by.append(user_id)
        self._emit(Kind.ACKNOWLEDGED, banner, user_id=user_id)
        self._changed()

    @callback
    def unsnooze(self, banner_id: str, user_id: str) -> None:
        """Ends the snooze that hides the banner from this user (a global one ends for all)."""
        banner = self.rules.get(banner_id) or self._get(banner_id)
        self._require_target(banner, user_id)
        if banner.snoozed_for(user_id) is None:
            raise HeadsUpError("not_snoozed", f"Banner {banner_id} is not snoozed")
        for key in (user_id, GLOBAL_SNOOZE_KEY):
            if banner.snoozed_until.pop(key, None) is not None and (
                cancel := self._snooze_timers.pop((banner.id, key), None)
            ):
                cancel()
        self._fire(EVENT_UNSNOOZED, banner, user_id=user_id, reason=UNSNOOZE_USER)
        self._emit(Kind.UNSNOOZED, banner, user_id=user_id)
        self._changed()

    @callback
    def can_acknowledge_any(self, banner: Banner) -> bool:
        """An acknowledgement would stop something and nobody has given one yet (D-204)."""
        return self.hub is not None and not banner.acknowledged_by and self.hub.ack_applies(banner)

    @callback
    def panel_clear(self, message_id: str) -> None:
        """Take one message back from every channel, from the panel (D-204)."""
        if message_id in self.rules:
            raise HeadsUpError(
                "rule_banner", f"Message {message_id} comes from a rule; disable or delete the rule"
            )
        if self.clear(message_id, all_channels=True) == 0:
            raise HeadsUpError("not_found", f"Message {message_id} not found")

    @callback
    def admin_clear(self, banner_id: str) -> None:
        if banner_id in self.rules:
            raise HeadsUpError(
                "rule_banner", f"Banner {banner_id} comes from a rule; disable or delete the rule"
            )
        self._get(banner_id)
        self._remove(banner_id, EVENT_CLEARED, reason="admin")
        self._changed()

    # Reads and subscriptions -----------------------------------------------------------

    @callback
    def is_active(self, banner: Banner) -> bool:
        return banner.active

    @callback
    def active_count(self) -> int:
        return sum(1 for b in self._all() if b.active and b.on_card and not self._held(b))

    @callback
    def visible(
        self, user_id: str, show_all: bool = False, show_snoozed: bool = False
    ) -> list[dict[str, Any]]:
        # show_all (admin) also returns waiting, dismissed and untargeted banners (D-008).
        # show_snoozed adds the viewer's snoozed banners, flagged, so the card can offer to end
        # the snooze (D-074).
        return [
            self._client(b, user_id)
            for b in self._all()
            if b.on_card
            and (
                show_all
                or (
                    b.active
                    and not self._held(b)
                    and user_id not in b.dismissed_by
                    and GLOBAL_SNOOZE_KEY not in b.dismissed_by
                    and (show_snoozed or b.snoozed_for(user_id) is None)
                    and self._targets(b, user_id)
                )
            )
        ]

    @callback
    def refresh(self) -> None:
        """Tell viewers to read the list again (a hold changed)."""
        self._notify()

    def _held(self, banner: Banner) -> bool:
        """A Summarize policy holds the message until its summary (D-105): not shown to viewers."""
        return self.hub is not None and self.hub.is_held(banner.id)

    @callback
    def subscribe(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        self._listeners.append(listener)

        @callback
        def unsubscribe() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return unsubscribe

    @callback
    def subscribe_transitions(self, listener: TransitionListener) -> CALLBACK_TYPE:
        self._transition_listeners.append(listener)

        @callback
        def unsubscribe() -> None:
            if listener in self._transition_listeners:
                self._transition_listeners.remove(listener)

        return unsubscribe

    # Watch rules -----------------------------------------------------------------------

    @callback
    def sync_rules(self, subentries: Mapping[str, ConfigSubentry], silent: bool = False) -> None:
        """Make the virtual banners match the enabled rule subentries (DESIGN §17).

        `silent` is used at setup: the state found then fires no events (D-058).
        """
        self._subentries = subentries
        wanted, multi, summaries, members = self._wanted_rules(subentries)
        self._watch_members(any(is_multi(sub.data) for sub in self._enabled_rules(subentries)))
        rules = {f"{RULE_ID_PREFIX}{sub.subentry_id}" for sub in self._enabled_rules(subentries)}
        for banner_id in [k for k in self._dismissed if rule_key(k) not in rules]:
            del self._dismissed[banner_id]  # the rule is gone or off
        for rule_id in [k for k in self._matched if k not in summaries]:
            del self._matched[rule_id]  # the rule is gone, off or shows one banner per entity
        changed = False
        self._syncing, self._sync_silent = True, silent
        for banner_id in list(self.rules):
            # A banner that changes its role (a member of a summary, or one of its own) is
            # taken back with the role it had, then built again.
            if banner_id not in wanted or (banner_id in self._members) != (banner_id in members):
                gone = self.rules.pop(banner_id)
                self._forget_wait(banner_id)
                self._cancel_snoozes(banner_id)
                self._cancel_progress(banner_id)
                self._cancel_age(banner_id)
                self._untrack_template(banner_id)
                self._capped.discard(banner_id)
                if self._ready and self._dismissed.pop(banner_id, None) is not None:
                    self._save()  # it no longer matches
                self._rule_sources.pop(banner_id, None)
                self._rule_template_entities.pop(banner_id, None)
                if gone.condition_met:
                    if not silent:
                        self._fire(EVENT_CLEARED, gone, reason="rule")
                    self._emit(Kind.HIDDEN, gone, Reason.RULE, silent=silent)
                changed = True
                self._multi.pop(banner_id, None)
        self._multi = multi
        self._summaries = summaries
        self._members = members
        for banner_id, source in wanted.items():
            if self.hub is not None and source.get("people"):
                # A switched-off recipient is not shown the banner; all of them off means nobody
                # (D-147, D-161). Part of the source, so a changed profile rebuilds the rule.
                source["people"] = self.hub.resolver.enabled_people(list(source["people"]))
            if self._rule_sources.get(banner_id) == source:
                continue
            old = self.rules.get(banner_id)
            self._rule_sources[banner_id] = source
            banner = self._build_rule(banner_id, source, old)
            self.rules[banner_id] = banner
            self._rule_audience(banner)
            self._track_template(banner)
            if banner_id in members:
                continue  # it only feeds its summary
            if banner.condition_met != bool(old and old.condition_met):
                if banner.condition_met:
                    if not silent:
                        self._fire(EVENT_CREATED, banner, severity=banner.severity)
                    self._emit(Kind.BECAME_VISIBLE, banner, silent=silent)
                else:
                    if not silent:
                        self._fire(EVENT_CLEARED, banner, reason="rule")
                    self._emit(Kind.HIDDEN, banner, Reason.RULE, silent=silent)
            elif banner.condition_met and old is not None and old.severity != banner.severity:
                # An edited rule that stays visible: its policies restart, as for an action (D-081).
                self._emit(Kind.SEVERITY_CHANGED, banner, silent=silent)
            elif banner.condition_met and old is not None and old.policy != banner.policy:
                # A changed policy choice must drop timers of the old one (a reminder that
                # kept showing after the rule was set to "none").
                self._emit(Kind.UPDATED, banner, silent=silent)
            changed = True
        for key in {rule_key(k) for k in self._capped}:
            changed |= self._promote(key)
        self._syncing = False
        for rule_id in summaries:
            changed |= self._refresh_summary(rule_id)
        self._sync_silent = False
        self._refresh_tracking()
        if changed and not silent:
            self._notify()

    @staticmethod
    def _enabled_rules(subentries: Mapping[str, ConfigSubentry]) -> list[ConfigSubentry]:
        return [
            sub
            for sub in subentries.values()
            if sub.subentry_type == RULE_SUBENTRY and sub.data.get("enabled", True)
        ]

    def _wanted_rules(
        self, subentries: Mapping[str, ConfigSubentry]
    ) -> tuple[dict[str, dict[str, Any]], dict[str, str], set[str], set[str]]:
        """What each rule banner is built from, by banner ID, which are one of several, which
        rules show a summary and which banners only feed one. A multi-entity rule gives one per
        matching entity; those already shown come first, so the limit does not take a banner
        away. A rule with show `summary` gives one banner of its own and hidden members."""
        wanted: dict[str, dict[str, Any]] = {}
        multi: dict[str, str] = {}
        summaries: set[str] = set()
        members: set[str] = set()
        for sub in self._enabled_rules(subentries):
            rule_id = f"{RULE_ID_PREFIX}{sub.subentry_id}"
            # The rule name stands in for {name} when there is no entity (template rules).
            source = {**sub.data, "rule_name": sub.title}
            if not is_multi(sub.data):
                wanted[rule_id] = source
                continue
            matches_ = {
                instance_id(self.hass, rule_id, entity_id): entity_id
                for entity_id in match_entities(self.hass, sub.data)
            }
            for key in MATCH_KEYS:
                source.pop(key, None)
            summary = sub.data.get("show") == SHOW_SUMMARY
            if summary:
                summaries.add(rule_id)
                wanted[rule_id] = {**source, SUMMARY_KEY: True}
            shown = lambda k: not (k in self.rules and self.rules[k].condition_met)  # noqa: E731
            for banner_id in sorted(matches_, key=shown):
                wanted[banner_id] = {**source, "entity_id": matches_[banner_id]}
                multi[banner_id] = matches_[banner_id]
                if summary:
                    members.add(banner_id)
        return wanted, multi, summaries, members

    def _full(self, banner_id: str) -> bool:
        """The rule of this match already shows as many banners as it may."""
        key = rule_key(banner_id)
        if key in self._summaries:
            return False  # the summary is one banner; its members are never shown
        return (
            sum(
                banner.condition_met is True
                for other, banner in self.rules.items()
                if other != banner_id and other in self._multi and rule_key(other) == key
            )
            >= MAX_RULE_BANNERS
        )

    def _promote(self, key: str) -> bool:
        """Fill free places of a rule with the matches the limit held back, by name."""
        held = sorted(
            (k for k in self._capped if rule_key(k) == key and k in self.rules),
            key=lambda k: entity_name(self.hass, self._multi[k]).casefold(),
        )
        changed = False
        for banner_id in held:
            if self._full(banner_id):
                break
            self._capped.discard(banner_id)
            changed |= self._apply_rule(self.rules[banner_id])
        return changed

    @callback
    def rule_preview(self, spec: Mapping[str, Any]) -> dict[str, Any]:
        """What a multi-entity rule would pick now, for the form. `for` is not waited for."""
        entity_ids = match_entities(self.hass, spec)
        operator = spec.get("operator", DEFAULT_OPERATOR)
        meeting = 0
        for entity_id in entity_ids:
            condition = {
                key: spec[key]
                for key in ("state", "attribute", "treat_unavailable_as")
                if spec.get(key)
            }
            condition |= {"entity_id": entity_id, "operator": operator}
            if operator not in NO_STATE_OPERATORS:
                condition.setdefault("state", ["on"])
                if check_state(operator, condition["state"]):
                    continue
            meeting += self._evaluate(condition) is True
        return {
            "matched": len(entity_ids),
            "meeting": meeting,
            "names": [entity_name(self.hass, e) for e in entity_ids],
            "limit": MAX_RULE_BANNERS,
            "push_limit": int(self.options[OPT_RATE_PER_DEVICE]),
        }

    def rule_counts(self, rule_id: str) -> tuple[int, int, int]:
        """Banners shown, entities matched and banners held back by the limit, for one rule."""
        ids = [
            k
            for k in self.rules
            if rule_key(k) == rule_id and (k != rule_id or rule_id not in self._summaries)
        ]
        if rule_id in self._summaries:
            # One banner stands for the matches that meet the condition.
            return int(self.rules[rule_id].active), len(ids), 0
        shown = sum(self.rules[k].active for k in ids)
        return shown, len(ids), sum(k in self._capped for k in ids)

    def _watch_members(self, wanted: bool) -> None:
        """Follow entities that appear, go or change their labels, area or device."""
        if not wanted:
            for unsub in self._member_unsubs:
                unsub()
            self._member_unsubs.clear()
            if self._member_timer:
                self._member_timer()
                self._member_timer = None
            return
        if self._member_unsubs:
            return
        self._member_unsubs = [
            self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._members_changed),
            self.hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, self._members_changed),
            async_track_state_added_domain(self.hass, MATCH_ALL, self._members_changed),
            async_track_state_removed_domain(self.hass, MATCH_ALL, self._members_changed),
        ]

    @callback
    def _members_changed(self, _event: Any) -> None:
        if self._member_timer is None:
            self._member_timer = async_call_later(self.hass, 1, self._resync_members)

    @callback
    def _resync_members(self, _now: datetime) -> None:
        self._member_timer = None
        # While Home Assistant starts, entities only appear: nothing is announced (D-058).
        self.sync_rules(self._subentries, silent=not self._ready)
        if not self._ready:
            self._notify()
        self._save()

    def _rule_audience(self, banner: Banner) -> None:
        """A rule that names an audience shows its banner to the people of the audience as of the
        moment it becomes visible, as a call does (D-131, D-242). Until that is worked out nobody
        sees it, so it never flashes up for everyone."""
        source = self._rule_sources.get(banner.id) or {}
        audience = source.get("audience")
        if not audience or self.hub is None:
            return
        banner.people = [BANNER_NOBODY]
        hub = self.hub

        async def resolve() -> None:
            people = await hub.resolver.banner_people(str(audience), banner.severity)
            if people and people != [BANNER_NOBODY]:
                people = hub.resolver.enabled_people(people) or [BANNER_NOBODY]
            if self.rules.get(banner.id) is banner and banner.people != people:
                banner.people = people
                self._changed()

        self.hass.async_create_task(resolve(), f"heads_up rule audience {banner.id}")

    def _build_rule(self, banner_id: str, source: Mapping[str, Any], old: Banner | None) -> Banner:
        now = dt_util.utcnow()
        condition: dict[str, Any]
        if source.get(SUMMARY_KEY):
            # It follows its members, not an entity of its own. The marker keeps `active`
            # tied to `condition_met`.
            condition = {SUMMARY_KEY: True}
        elif source.get("template"):
            condition = {"template": source["template"]}
        else:
            condition = {"entity_id": source["entity_id"]}
            if source.get("operator", DEFAULT_OPERATOR) not in NO_STATE_OPERATORS:
                condition["state"] = list(source.get("state") or ["on"])
            if source.get("operator", DEFAULT_OPERATOR) != DEFAULT_OPERATOR:
                condition["operator"] = source["operator"]
            if source.get("attribute"):
                condition["attribute"] = source["attribute"]
        met: bool
        if SUMMARY_KEY in condition:
            # A summary is shown or hidden by `_refresh_summary`; a rebuilt one stays as it was.
            self._cancel_wait(banner_id)
            self._cancel_snoozes(banner_id)
            self._untrack_template(banner_id)
            met = bool(old and old.condition_met)
        else:
            if source.get("for"):
                condition["for"] = int(source["for"])
            self._cancel_wait(banner_id)
            self._cancel_snoozes(banner_id)
            self._untrack_template(banner_id)
            treat = source.get("treat_unavailable_as")
            if treat and "entity_id" in condition:
                condition["treat_unavailable_as"] = treat
            met = self._evaluate(condition) is True
            if met and condition.get("for"):
                carried = self._restored.get(banner_id)
                if carried and carried["done"] and carried["condition"] == condition:
                    # It had already waited before the restart: shown again, without events (D-323).
                    self._waits[banner_id] = self._restored.pop(banner_id)
                else:
                    # True now, but it counts only after `for` seconds (D-066).
                    met = False
                    self._start_wait_for(banner_id, condition)
            if banner_id in self._multi:
                if met and not (old and old.condition_met) and self._full(banner_id):
                    met = False
                    self._capped.add(banner_id)
                else:
                    self._capped.discard(banner_id)
                if self._evaluate(condition) is False:
                    self._dismissed.pop(banner_id, None)
        dismissible = source.get("dismissible", False)
        built = Banner(
            id=banner_id,
            message=self._rule_message(banner_id, source),
            title=source.get("title") or None,
            severity=source.get("severity", DEFAULT_SEVERITY),
            icon=source.get("icon") or None,
            dismissible=dismissible,
            # A rule without the field keeps the per-user dismissal of earlier versions, whatever
            # the option default says (D-073).
            dismiss_scope=source.get("dismiss_scope") or "user",
            actions=[{"dismiss": False, **a} for a in source.get("actions", [])],
            tap_action=source.get("tap_action"),
            image=source.get("image") or None,
            color=source.get("color") or None,
            icon_url=source.get("icon_url") or None,
            subtitle=source.get("subtitle") or None,
            progress=dict(source["progress"]) if source.get("progress") else None,
            progress_value=self._percent(source.get("progress")),
            snoozable=dismissible and source.get("snoozable", self.options[OPT_DEFAULT_SNOOZABLE]),
            snooze_scope=source.get("snooze_scope") or self.options[OPT_DEFAULT_SNOOZE_SCOPE],
            snooze_options=list(
                source.get("snooze_options") or self.options[OPT_DEFAULT_SNOOZE_OPTIONS]
            ),
            snooze_custom=bool(source.get("snooze_custom")),
            tag=RULE_TAG,
            policy=(source.get("policy") or None),
            source=SOURCE_RULE,
            acknowledged_by=(
                list(old.acknowledged_by)
                if old and old.severity == source.get("severity", DEFAULT_SEVERITY)
                else []
            ),
            condition=condition,
            mode="recurring",
            people=list(source.get("people", [])),
            condition_met=met,
            ever_met=met,
            created_at=old.created_at if old else now,
            updated_at=now,
            dismissed_by=list(self._dismissed.get(banner_id, [])),
        )
        self._arm_age(built)
        return built

    def _rule_message(self, banner_id: str, source: Mapping[str, Any]) -> str:
        if source.get(SUMMARY_KEY):
            return self._summary_message(banner_id, source)
        # `{name}` first, then the template (D-055, D-063).
        entity_id = source.get("entity_id")
        state = self.hass.states.get(entity_id) if entity_id else None
        multi = banner_id in self._multi
        name = (state.attributes.get("friendly_name") if state else None) or (
            entity_id or source.get("rule_name", "")
        )
        if multi:
            assert entity_id is not None
            name = entity_name(self.hass, entity_id)
        message = str(source["message"]).replace("{name}", str(name))
        self._rule_template_entities.pop(banner_id, None)
        if any(token in message for token in ("{{", "{%", "{#")):
            info = Template(message, self.hass).async_render_to_info(
                {"entity_id": entity_id} if multi else None, parse_result=False
            )
            if info.exception:
                _LOGGER.warning(
                    "Rule message of %s failed to render: %s", banner_id, info.exception
                )
            else:
                self._rule_template_entities[banner_id] = set(info.entities)
                message = str(info.result())
        if not multi:
            return message
        # Filled in after the template: a value from a device is text, never a template.
        assert entity_id is not None
        area_id = area_id_of(self.hass, entity_id)
        area = ar.async_get(self.hass).async_get_area(area_id) if area_id else None
        return message.replace("{area}", area.name if area else "").replace(
            "{state}", state.state if state else ""
        )

    # Summary banner (D-329) --------------------------------------------------------------

    def _summary_entities(self, rule_id: str) -> list[str]:
        """The entities of a summary rule that meet the condition now, by name."""
        return sorted(
            (
                self._multi[key]
                for key in self._members
                if rule_key(key) == rule_id and (b := self.rules.get(key)) and b.condition_met
            ),
            key=lambda entity_id: entity_name(self.hass, entity_id).casefold(),
        )

    def _summary_message(self, banner_id: str, source: Mapping[str, Any]) -> str:
        """`{count}` and `{names}` after the template, so a name is never a template."""
        names = [entity_name(self.hass, e) for e in self._summary_entities(banner_id)]
        listed = ", ".join(names[:SUMMARY_NAMES])
        if len(names) > SUMMARY_NAMES:
            listed += f" and {len(names) - SUMMARY_NAMES} more"
        message = str(source["message"]).replace("{name}", str(source.get("rule_name", "")))
        self._rule_template_entities.pop(banner_id, None)
        if any(token in message for token in ("{{", "{%", "{#")):
            info = Template(message, self.hass).async_render_to_info(
                {"count": len(names)}, parse_result=False
            )
            if info.exception:
                _LOGGER.warning(
                    "Rule message of %s failed to render: %s", banner_id, info.exception
                )
            else:
                self._rule_template_entities[banner_id] = set(info.entities)
                message = str(info.result())
        return message.replace("{count}", str(len(names))).replace("{names}", listed)

    def _member_changed(self, banner_id: str) -> None:
        """One entity of a summary rule began or stopped meeting the condition."""
        if not self._syncing:  # a sync looks at every summary once, when it is done
            self._refresh_summary(rule_key(banner_id))

    def _refresh_summary(self, rule_id: str) -> bool:
        """Show, update or hide the summary of a rule from the entities that meet its condition.

        An entity that was not counted yet makes a new occurrence of a shown summary: a
        dismissal and an acknowledgement end, a snooze ends, the push goes out again and the
        policies start over. One that leaves only changes the text.
        """
        banner = self.rules.get(rule_id)
        if banner is None or rule_id not in self._summaries:
            return False
        silent = self._sync_silent or self._silent
        entities = self._summary_entities(rule_id)
        counted = set(self._matched.get(rule_id, ()))
        message = self._summary_message(rule_id, self._rule_sources[rule_id])
        changed = message != banner.message
        banner.message = message
        if not entities:
            if not self._ready:
                return changed  # entities are still loading; the stored set stands
            if self._matched.pop(rule_id, None) is not None:
                self._save()
            if banner.condition_met:
                banner.condition_met = False
                banner.dismissed_by.clear()
                self._dismissed.pop(rule_id, None)
                banner.acknowledged_by.clear()
                self._cancel_snoozes(rule_id)
                if not silent:
                    self._fire(EVENT_CLEARED, banner, reason="rule")
                self._emit(Kind.HIDDEN, banner, Reason.CONDITION, silent=silent)
                changed = True
            return changed
        if set(entities) != counted:
            self._matched[rule_id] = list(entities)
            self._save()
        renewed = banner.condition_met and bool(set(entities) - counted) and not silent
        if renewed:
            banner.dismissed_by.clear()
            self._dismissed.pop(rule_id, None)
            banner.acknowledged_by.clear()
            self._cancel_snoozes(rule_id)
            self._fire(EVENT_UPDATED, banner, severity=banner.severity)
            self._emit(Kind.HIDDEN, banner, Reason.CONDITION)
            banner.condition_met = False
        if not banner.condition_met:
            banner.condition_met = True
            banner.updated_at = dt_util.utcnow()
            self._rule_audience(banner)
            if not renewed and not silent:
                self._fire(EVENT_CREATED, banner, severity=banner.severity)
            self._emit(Kind.BECAME_VISIBLE, banner, silent=silent)
            return True
        if changed:
            self._emit(Kind.UPDATED, banner, silent=silent)
        return changed

    def _apply_rule(self, banner: Banner, elapsed: bool = False) -> bool:
        # Unavailable, unknown and removed entities hide the banner (D-053).
        if banner.id in self._summaries:
            return self._refresh_summary(banner.id)  # a template in its text changed
        assert banner.condition is not None
        self._arm_age(banner)
        value = self._evaluate(banner.condition)
        if value is False:
            self._drop_restored(banner.id)
        met = self._effective(banner, value is True, elapsed)
        if met is None:
            met = banner.condition_met is True
        multi = banner.id in self._multi
        if multi:
            if value is not True:
                self._capped.discard(banner.id)
            elif met and not banner.condition_met and self._full(banner.id):
                met = False
                self._capped.add(banner.id)
            if value is False and self._dismissed.pop(banner.id, None) is not None:
                banner.dismissed_by.clear()
                self._save()
        message = self._rule_message(banner.id, self._rule_sources[banner.id])
        changed = message != banner.message
        banner.message = message
        if met != banner.condition_met:
            banner.condition_met = met
            changed = True
            if met:
                banner.updated_at = dt_util.utcnow()  # the card's "time ago" counts from the flip
                self._rule_audience(banner)
                self._fire(EVENT_CREATED, banner, severity=banner.severity)
                self._emit(Kind.BECAME_VISIBLE, banner)
            else:
                # A dismissal lasts until the condition flips (D-056). One of several keeps it
                # while the entity has no value: that does not say it stopped matching.
                if not multi or value is False:
                    banner.dismissed_by.clear()
                    self._dismissed.pop(banner.id, None)
                banner.acknowledged_by.clear()  # a new occurrence needs a new acknowledgement
                self._cancel_snoozes(banner.id)
                self._fire(EVENT_CLEARED, banner, reason="rule")
                self._emit(Kind.HIDDEN, banner, Reason.CONDITION)
                if multi:
                    self._promote(rule_key(banner.id))
        elif changed and banner.condition_met:
            self._emit(Kind.UPDATED, banner)  # same rule, new message text
        return changed

    # Internals -------------------------------------------------------------------------

    def _client(self, banner: Banner, user_id: str) -> dict[str, Any]:
        data = banner.to_client(user_id, self.options.get(OPT_SEVERITY_DISPLAY))
        # Who acknowledged is shown as first names (D-116); a user without a person is counted only.
        data["acknowledged"] = bool(banner.acknowledged_by)
        data["acknowledged_by"] = [
            name for user in banner.acknowledged_by if (name := self._first_name(user))
        ]
        data["acknowledged_count"] = len(banner.acknowledged_by)
        # The Acknowledge button: a policy applies, nobody acknowledged yet, the viewer is a target.
        data["can_acknowledge"] = (
            self.hub is not None
            and not banner.acknowledged_by
            and self._targets(banner, user_id)
            and self.hub.ack_applies(banner)
        )
        if banner.id in self.rules:
            # The card hides "Clear for everyone": a rule banner is disabled or deleted instead.
            data["rule"] = True
        return data

    def _first_name(self, user_id: str) -> str | None:
        for state in self.hass.states.async_all("person"):
            if state.attributes.get("user_id") == user_id:
                words = str(state.attributes.get("friendly_name") or "").split()
                return words[0] if words else None
        return None

    def _all(self) -> Iterator[Banner]:
        # The members of a summary only feed it; nobody sees or hears them (D-329).
        return chain(
            self.banners.values(),
            (b for b in self.rules.values() if b.id not in self._members),
        )

    @callback
    def is_member(self, banner_id: str) -> bool:
        """A per-entity banner of a rule that shows a summary: it never reaches a viewer."""
        return banner_id in self._members

    def _require_target(self, banner: Banner, user_id: str) -> None:
        """Dismiss, snooze and unsnooze act only for a person the banner is addressed to (D-156)
        or was delivered to (D-331)."""
        if not self._may_act(banner, user_id):
            raise HeadsUpError("not_targeted", f"Banner {banner.id} is not addressed to you")

    def _may_act(self, banner: Banner, user_id: str) -> bool:
        """The people of the message, and whoever a policy brought it to: an escalation reaches
        people the call does not name, and their buttons have to work too (D-331)."""
        return self._targets(banner, user_id) or (
            self.hub is not None and self.hub.has_delivery(banner.id, user_id)
        )

    def _targets(self, banner: Banner, user_id: str) -> bool:
        if not banner.people:
            return True
        # Person entities carry the linked user in their user_id attribute (HA_API_NOTES N-10).
        for person in banner.people:
            if (state := self.hass.states.get(person)) and state.attributes.get(
                "user_id"
            ) == user_id:
                return True
        return False

    def _evaluate(self, condition: Mapping[str, Any]) -> bool | None:
        if "template" in condition:
            return self._render_condition(condition["template"])
        state = self.hass.states.get(condition["entity_id"])
        if state is None:
            return None
        if state.state in _NO_STATE:
            # No value to judge, unless the call says what an unavailable entity counts as (D-195).
            return {"met": True, "not_met": False}.get(str(condition.get("treat_unavailable_as")))
        return matches(condition, self._compared(condition, state))

    def _compared(self, condition: Mapping[str, Any], state: State) -> str | None:
        """The text a condition is compared with: the state, or the named attribute."""
        if (attribute := condition.get("attribute")) is not None:
            raw = state.attributes.get(attribute)
            # None and empty containers have no value; everything else is compared as text.
            value = None if raw is None else "" if raw in ([], {}, ()) else str(raw)
        else:
            value = state.state
        return value

    def _arm_age(self, banner: Banner) -> None:
        """Re-evaluate when a timestamp gets old enough for `older_than`."""
        self._cancel_age(banner.id)
        condition = banner.condition
        if condition is None or "entity_id" not in condition:
            return
        state = self.hass.states.get(condition["entity_id"])
        if state is None or state.state in _NO_STATE:
            return
        due = due_at(condition, self._compared(condition, state))
        if due is not None and due > dt_util.utcnow():
            self._age_timers[banner.id] = async_track_point_in_utc_time(
                self.hass, partial(self._age_due, banner.id), due
            )

    def _cancel_age(self, banner_id: str) -> None:
        if cancel := self._age_timers.pop(banner_id, None):
            cancel()

    @callback
    def _age_due(self, banner_id: str, _now: datetime) -> None:
        self._age_timers.pop(banner_id, None)
        if (banner := self.banners.get(banner_id)) is not None:
            changed = self._apply_condition(banner)
        elif (banner := self.rules.get(banner_id)) is not None:
            changed = self._apply_rule(banner)
        else:
            return
        if changed:
            self._changed()

    def _render_condition(self, source: str) -> bool | None:
        """Truth of a template condition; None if it cannot be rendered (D-067)."""
        try:
            return result_as_boolean(Template(source, self.hass).async_render())
        except TemplateError as err:
            _LOGGER.debug("Condition template failed: %s", err)
            return None

    def _effective(self, banner: Banner, raw: bool | None, elapsed: bool) -> bool | None:
        """Result to apply now, or None for no change. Handles the `for` wait (D-066).

        A true result with `for` first reports False (never evaluated) or nothing (already
        false) and starts a timer; the timer's own call comes back with `elapsed`.
        """
        assert banner.condition is not None
        delay = banner.condition.get("for")
        if raw is None:
            return None
        if not delay or raw is False:
            self._cancel_wait(banner.id)
            return raw
        if elapsed:
            return True
        if banner.condition_met is True:
            return None
        if banner.id not in self._for_timers:
            self._start_wait(banner)
        return False if banner.condition_met is None else None

    def _apply_condition(self, banner: Banner, elapsed: bool = False) -> bool:
        """Re-evaluate one banner's condition. Returns True if anything changed."""
        assert banner.condition is not None
        self._arm_age(banner)
        value = self._evaluate(banner.condition)
        if value is False:
            self._drop_restored(banner.id)
        met = self._effective(banner, value, elapsed)
        if met is None or met == banner.condition_met:
            return False
        previous, banner.condition_met = banner.condition_met, met
        if met:
            if banner.mode == "recurring" and previous is False:
                banner.dismissed_by.clear()
                banner.acknowledged_by.clear()
                self._cancel_snoozes(banner.id)
            banner.ever_met = True
            if previous is not True:
                self._emit(Kind.BECAME_VISIBLE, banner)
        elif banner.mode == "once" and banner.ever_met:
            self._remove(banner.id, EVENT_CLEARED, reason="condition")
        elif previous is True:
            self._emit(Kind.HIDDEN, banner, Reason.CONDITION)
        return True

    @callback
    def _on_state_change(self, event: Event[EventStateChangedData]) -> None:
        entity_id = event.data["entity_id"]
        old, new = event.data["old_state"], event.data["new_state"]
        changed = False
        if entity_id.startswith("person."):
            old_user = old.attributes.get("user_id") if old else None
            new_user = new.attributes.get("user_id") if new else None
            changed = old_user != new_user
        for banner in list(self.banners.values()):
            if banner.condition is None or banner.condition.get("entity_id") != entity_id:
                continue
            if new is None:
                _LOGGER.warning(
                    "Condition entity %s was removed; banner %s keeps its visibility",
                    entity_id,
                    banner.id,
                )
                continue
            changed |= self._apply_condition(banner)
        for banner in list(self.rules.values()):
            if (
                banner.condition is not None and banner.condition.get("entity_id") == entity_id
            ) or entity_id in self._rule_template_entities.get(banner.id, ()):
                changed |= self._apply_rule(banner)
        for banner in [*self.banners.values(), *self.rules.values()]:
            if _progress_entity(banner) == entity_id:
                changed |= self._progress_changed(banner)
        if changed:
            self._changed()

    # Progress bar (D-256) --------------------------------------------------------------

    def _percent(self, spec: Mapping[str, Any] | None) -> int | None:
        if not spec:
            return None
        if "value" in spec:  # a number the caller gives (D-263)
            return percent(str(spec["value"]), spec)
        state = self.hass.states.get(spec["entity_id"])
        if state is None or state.state in _NO_STATE:
            return None
        return percent(state.state, spec)

    def _progress_changed(self, banner: Banner) -> bool:
        value = self._percent(banner.progress)
        if value == banner.progress_value:
            return False
        banner.progress_value = value
        last = self._progress_last.get(banner.id)
        now = time.monotonic()
        # The message's own interval, else the push channel setting (D-263).
        assert banner.progress is not None
        interval = float(
            banner.progress.get("interval") or self.options[OPT_PUSH_PROGRESS_INTERVAL]
        )
        if last is None or now - last >= interval or value in (0, 100):
            self._progress_emit(banner.id)
        elif banner.id not in self._progress_timers:
            # The newest value goes out when the interval is over, so the end is never lost.
            self._progress_timers[banner.id] = async_call_later(
                self.hass, interval - (now - last), partial(self._progress_due, banner.id)
            )
        return True

    @callback
    def _progress_due(self, banner_id: str, _now: datetime) -> None:
        self._progress_timers.pop(banner_id, None)
        self._progress_emit(banner_id)

    def _progress_emit(self, banner_id: str) -> None:
        if cancel := self._progress_timers.pop(banner_id, None):
            cancel()
        banner = self.banners.get(banner_id) or self.rules.get(banner_id)
        if banner is None or not banner.active:
            return
        self._progress_last[banner_id] = time.monotonic()
        self._emit(Kind.PROGRESS, banner)

    def _cancel_progress(self, banner_id: str) -> None:
        if cancel := self._progress_timers.pop(banner_id, None):
            cancel()
        self._progress_last.pop(banner_id, None)

    def _refresh_tracking(self) -> None:
        wanted = {
            b.condition["entity_id"]
            for b in self.banners.values()
            if b.condition and "entity_id" in b.condition
        }
        wanted |= {
            b.condition["entity_id"]
            for b in self.rules.values()
            if b.condition and "entity_id" in b.condition
        }
        wanted |= {e for entities in self._rule_template_entities.values() for e in entities}
        wanted |= {e for b in self._all() if (e := _progress_entity(b))}
        wanted |= {p for b in self._all() for p in b.people}
        if wanted == self.tracked_entities:
            return
        if self._untrack:
            self._untrack()
            self._untrack = None
        self.tracked_entities = wanted
        if wanted:
            # One listener for all condition and person entities (HA_API_NOTES N-7).
            self._untrack = async_track_state_change_event(
                self.hass, list(wanted), self._on_state_change
            )

    def _new_id(self) -> str:
        while (banner_id := f"hu_{secrets.token_hex(5)}") in self.banners:
            pass
        return banner_id

    def _get(self, banner_id: str) -> Banner:
        if (banner := self.banners.get(banner_id)) is None:
            raise HeadsUpError("not_found", f"Banner {banner_id} not found")
        return banner

    def _evict_one(self) -> str:
        candidates = [b for b in self.banners.values() if b.severity != "critical"]
        if not self.options[OPT_EVICT] or not candidates:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="too_many_banners",
                translation_placeholders={"max": str(self.options[OPT_MAX_BANNERS])},
            )
        victim = min(candidates, key=lambda b: (SEVERITIES.index(b.severity), b.updated_at))
        self._remove(victim.id, EVENT_CLEARED, reason="evicted")
        return victim.id

    def _remove(self, banner_id: str, event: str, **extra: Any) -> None:
        banner = self.banners.pop(banner_id)
        if cancel := self._timers.pop(banner_id, None):
            cancel()
        self._forget_wait(banner_id)
        self._cancel_snoozes(banner_id)
        self._cancel_progress(banner_id)
        self._cancel_age(banner_id)
        self._untrack_template(banner_id)
        self._fire(event, banner, **extra)
        reason = extra.get("reason")
        if event == EVENT_EXPIRED:
            reason = Reason.EXPIRED
        elif event == EVENT_DISMISSED:
            reason = Reason.DISMISSED_GLOBAL
        self._emit(
            Kind.HIDDEN,
            banner,
            _REASONS.get(reason or "", Reason.CLEARED),
            # Who dismissed it for everyone: the inbox reads that person's item (D-264).
            extra.get("user_id") if event == EVENT_DISMISSED else None,
        )

    def _start_wait(self, banner: Banner) -> None:
        assert banner.condition is not None
        self._start_wait_for(banner.id, banner.condition)

    def _start_wait_for(self, banner_id: str, condition: Mapping[str, Any]) -> None:
        """Arm the timer for the rest of `for`: all of it, unless a stored start applies."""
        self._cancel_timer(banner_id)
        now = dt_util.utcnow()
        wait = self._waits.get(banner_id)
        if wait is None or wait["condition"] != condition:
            carried = self._restored.pop(banner_id, None)
            if carried and carried["condition"] == condition:
                wait = carried
            else:
                wait = {"since": now, "condition": dict(condition), "done": False}
            self._waits[banner_id] = wait
            self._save()
        left = condition["for"] - (now - wait["since"]).total_seconds()
        if left <= 0 and not self._ready:
            self._due.add(banner_id)  # shown once everything listens (`async_ready`)
            return
        self._for_timers[banner_id] = async_call_later(
            self.hass, max(left, 0), partial(self._for_elapsed, banner_id)
        )

    def _cancel_timer(self, banner_id: str) -> None:
        self._due.discard(banner_id)
        if cancel := self._for_timers.pop(banner_id, None):
            cancel()

    def _cancel_wait(self, banner_id: str) -> None:
        self._cancel_timer(banner_id)
        if self._waits.pop(banner_id, None) is not None:
            self._save()

    def _forget_wait(self, banner_id: str) -> None:
        """The message is new or gone: nothing of an earlier wait applies to it."""
        self._cancel_wait(banner_id)
        if self._restored.pop(banner_id, None) is not None:
            self._save()

    def _drop_restored(self, banner_id: str) -> None:
        """A false condition ends a stored wait, once entities had the time to load."""
        if self._ready and self._restored.pop(banner_id, None) is not None:
            self._save()

    @callback
    def async_ready(self, _hass: HomeAssistant | None = None) -> None:
        """Home Assistant has started: show what ran out meanwhile, drop what no longer applies."""
        self._ready = True
        for banner_id in list(self._due):
            self._for_elapsed(banner_id, dt_util.utcnow())
        for banner_id in list(self._restored):
            banner = self.banners.get(banner_id) or self.rules.get(banner_id)
            if banner is None or banner.condition is None:
                del self._restored[banner_id]
                self._save()
            elif self._evaluate(banner.condition) is False:
                self._drop_restored(banner_id)

    @callback
    def _for_elapsed(self, banner_id: str, _now: datetime) -> None:
        self._for_timers.pop(banner_id, None)
        self._due.discard(banner_id)
        banner = self.banners.get(banner_id) or self.rules.get(banner_id)
        if banner is None or banner.condition is None:
            return
        wait = self._waits.get(banner_id)
        if wait is not None and self._evaluate(banner.condition) is None:
            # No value yet (an integration still loading): the start stays for later.
            self._restored[banner_id] = self._waits.pop(banner_id)
        if banner_id in self.banners:
            changed = self._apply_condition(banner, elapsed=True)
            if banner_id in self._waits and banner.condition_met:
                del self._waits[banner_id]  # the stored banner keeps the result itself
                self._save()
        else:
            changed = self._apply_rule(banner, elapsed=True)
            if banner_id in self._waits and banner.condition_met:
                self._waits[banner_id]["done"] = True
                self._save()
        if changed:
            self._changed()

    def _track_template(self, banner: Banner) -> None:
        """Re-evaluate a template condition when what it reads changes (HA_API_NOTES N-67)."""
        if banner.condition is None or "template" not in banner.condition:
            return
        self._untrack_template(banner.id)
        template = Template(banner.condition["template"], self.hass)
        self._template_trackers[banner.id] = async_track_template_result(
            self.hass,
            [TrackTemplate(template, None)],
            partial(self._template_changed, banner.id),
        )

    def _untrack_template(self, banner_id: str) -> None:
        if tracker := self._template_trackers.pop(banner_id, None):
            tracker.async_remove()

    @callback
    def _template_changed(
        self,
        banner_id: str,
        _event: Event[EventStateChangedData] | None,
        _updates: list[TrackTemplateResult],
    ) -> None:
        if (banner := self.banners.get(banner_id)) is not None:
            changed = self._apply_condition(banner)
        elif (rule := self.rules.get(banner_id)) is not None:
            changed = self._apply_rule(rule)
        else:
            return
        if changed:
            self._changed()

    def _schedule(self, banner: Banner) -> None:
        if cancel := self._timers.pop(banner.id, None):
            cancel()
        if banner.expires_at is not None:
            # HA_API_NOTES N-7
            self._timers[banner.id] = async_track_point_in_utc_time(
                self.hass, partial(self._expire, banner.id), banner.expires_at
            )

    @callback
    def _expire(self, banner_id: str, _now: datetime) -> None:
        self._timers.pop(banner_id, None)
        if banner_id in self.banners:
            self._remove(banner_id, EVENT_EXPIRED)
            self._changed()

    def _schedule_snooze(self, banner_id: str, key: str, until: datetime) -> None:
        if cancel := self._snooze_timers.pop((banner_id, key), None):
            cancel()
        # HA_API_NOTES N-7
        self._snooze_timers[(banner_id, key)] = async_track_point_in_utc_time(
            self.hass, partial(self._snooze_elapsed, banner_id, key), until
        )

    @callback
    def _snooze_elapsed(self, banner_id: str, key: str, _now: datetime) -> None:
        self._snooze_timers.pop((banner_id, key), None)
        banner = self.banners.get(banner_id) or self.rules.get(banner_id)
        if banner is not None and banner.snoozed_until.pop(key, None) is not None:
            self._fire_snooze_ended(banner, key)
            self._emit(
                Kind.UNSNOOZED,
                banner,
                Reason.ELAPSED,
                None if key == GLOBAL_SNOOZE_KEY else key,
            )
            self._changed()

    def _cancel_snoozes(self, banner_id: str) -> None:
        for timer_key in [k for k in self._snooze_timers if k[0] == banner_id]:
            self._snooze_timers.pop(timer_key)()
        banner = self.banners.get(banner_id) or self.rules.get(banner_id)
        if banner is not None:
            banner.snoozed_until.clear()

    def _restore_snoozes(self, banner: Banner, now: datetime) -> bool:
        """Re-arm stored snoozes; returns True if ended ones were dropped."""
        ended = [key for key, until in banner.snoozed_until.items() if until <= now]
        for key in ended:
            del banner.snoozed_until[key]
            self._fire_snooze_ended(banner, key)  # ran out while Home Assistant was down
        for key, until in banner.snoozed_until.items():
            self._schedule_snooze(banner.id, key, until)
        return bool(ended)

    def _emit(
        self,
        kind: Kind,
        banner: Banner,
        reason: str | None = None,
        user_id: str | None = None,
        silent: bool = False,
    ) -> None:
        if banner.id in self._members:
            self._member_changed(banner.id)
            return
        if not self._transition_listeners:
            return
        transition = BannerTransition(
            kind, deepcopy(banner), reason, user_id, silent or self._silent
        )
        for listener in list(self._transition_listeners):
            listener(transition)

    def _fire_snooze_ended(self, banner: Banner, key: str) -> None:
        """A snooze ran out by itself (D-221); a global one has no user."""
        user_id = None if key == GLOBAL_SNOOZE_KEY else key
        self._fire(EVENT_UNSNOOZED, banner, user_id=user_id, reason=UNSNOOZE_ENDED)

    def _fire(self, event: str, banner: Banner, **extra: Any) -> None:
        if banner.id in self._members:
            return
        data = {"id": banner.id, "tag": banner.tag, **extra}
        if entity_id := self._multi.get(banner.id):
            data["entity_id"] = entity_id
        self.hass.bus.async_fire(event, data)

    def _data(self) -> dict[str, Any]:
        data: dict[str, Any] = {"banners": [b.to_dict() for b in self.banners.values()]}
        if self._dismissed:
            data["dismissed"] = self._dismissed
        if self._matched:
            data["matched"] = self._matched
        if waits := {**self._restored, **self._waits}:
            data["waits"] = {
                key: {**wait, "since": wait["since"].isoformat()} for key, wait in waits.items()
            }
        return data

    def _save(self) -> None:
        self._store.async_delay_save(self._data, SAVE_DELAY)

    def _changed(self) -> None:
        self._save()
        self._notify()

    def _notify(self) -> None:
        self._refresh_tracking()
        for listener in list(self._listeners):
            listener()
