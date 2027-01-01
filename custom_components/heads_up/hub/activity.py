"""Record for the panel: the log of last actions and the recent messages (D-118).

Both are bounded by the History settings. They are saved in the history store and loaded again
at start (D-324). The log answers "what happened lately"; the delivery trace of `trace.py`
answers "why did this not arrive".
"""

from __future__ import annotations

from collections import OrderedDict, deque
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

from homeassistant.util import dt as dt_util

# The newest messages that the hourly chart counts; a busier house undercounts the oldest hours.
CREATED_KEEP = 5000

KINDS = (
    "created",
    "escalation_sent",
    "reminder_sent",
    "acknowledged",
    "dismissed",
    "snoozed",
    "unsnoozed",
    "summary_sent",
    "fallback_sent",
    "deliver_sent",
    "skipped",
    "failed",
    "expired",
    "cleared",
)


@dataclass(frozen=True, slots=True)
class Activity:
    time: str  # ISO 8601, UTC
    kind: str
    message_id: str
    title: str | None = None
    severity: str | None = None
    detail: str | None = None  # channels, a name, a reason: the panel words it


def _stamp(value: Any) -> float | None:
    """The time of an ISO 8601 text as seconds, or None for anything unreadable."""
    if not isinstance(value, str) or (when := dt_util.parse_datetime(value)) is None:
        return None
    return when.timestamp()


class ActivityLog:
    def __init__(self, size: int) -> None:
        self._entries: deque[Activity] = deque(maxlen=max(1, size))
        self._created: deque[tuple[float, str]] = deque(maxlen=CREATED_KEEP)
        self.changed: Callable[[], None] = lambda: None  # set by the engine: save the history

    def dump(self) -> list[dict[str, Any]]:
        """Oldest first, as stored."""
        return [asdict(e) for e in self._entries]

    def load(self, items: Any) -> None:
        """Read the stored entries; an unreadable one is skipped. Reports no change."""
        self._entries.clear()
        self._created.clear()
        for item in items if isinstance(items, list) else []:
            if (
                isinstance(item, dict)
                and isinstance(item.get("kind"), str)
                and isinstance(item.get("message_id"), str)
                and _stamp(item.get("time")) is not None
            ):
                self._append(
                    Activity(
                        item["time"],
                        item["kind"],
                        item["message_id"],
                        *(item.get(k) if isinstance(item.get(k), str) else None for k in _TEXTS),
                    )
                )

    def prune(self, cutoff: float) -> int:
        """Drop the entries before `cutoff` (seconds); returns how many."""
        keep = [e for e in self._entries if (_stamp(e.time) or 0) >= cutoff]
        dropped = len(self._entries) - len(keep)
        if dropped:
            self._entries = deque(keep, maxlen=self._entries.maxlen)
            self._created = deque((c for c in self._created if c[0] >= cutoff), maxlen=CREATED_KEEP)
        return dropped

    def clear(self) -> None:
        self._entries.clear()
        self._created.clear()
        self.changed()

    def resize(self, size: int) -> None:
        self._entries = deque(self._entries, maxlen=max(1, size))

    def add(self, entry: Activity) -> None:
        self._append(entry)
        self.changed()

    def _append(self, entry: Activity) -> None:
        self._entries.append(entry)
        if entry.kind == "created":
            stamp = datetime.fromisoformat(entry.time).timestamp()
            self._created.append((stamp, entry.severity or "info"))

    def created_histogram(self, now: float, hours: int = 24) -> dict[str, Any]:
        """Messages created per hour over the last `hours` hours, oldest hour first.

        Hours are rolling: the last bucket holds the last 60 minutes before `now`. Each bucket
        counts by severity so the panel can stack it. Memory only, like the log.
        """
        buckets: list[dict[str, Any]] = [{"total": 0, "by": {}} for _ in range(hours)]
        for stamp, severity in self._created:
            age = now - stamp
            if age < 0 or age >= hours * 3600:
                continue
            bucket = buckets[hours - 1 - int(age // 3600)]
            bucket["total"] += 1
            bucket["by"][severity] = bucket["by"].get(severity, 0) + 1
        return {
            "hours": hours,
            "buckets": buckets,
            "total": sum(b["total"] for b in buckets),
            "peak": max(b["total"] for b in buckets),
        }

    def latest(self, limit: int | None = None) -> list[dict[str, Any]]:
        """Newest first."""
        found = [asdict(e) for e in reversed(self._entries)]
        return found[:limit] if limit else found

    def __len__(self) -> int:
        return len(self._entries)


_TEXTS = ("title", "severity", "detail")


class RecentMessages:
    """The messages the hub has seen lately, newest first; an id is listed once."""

    def __init__(self, size: int) -> None:
        self._size = max(1, size)
        self._items: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self.changed: Callable[[], None] = lambda: None  # set by the engine: save the history

    def dump(self) -> list[dict[str, Any]]:
        """Oldest first, as stored."""
        return [dict(item, id=key) for key, item in self._items.items()]

    def load(self, items: Any) -> None:
        """Read the stored messages, oldest first; an unreadable one is skipped. Nothing is
        reported as a change."""
        self._items.clear()
        for item in items if isinstance(items, list) else []:
            if (
                isinstance(item, dict)
                and isinstance(item.get("id"), str)
                and _stamp(item.get("created_at")) is not None
            ):
                self._items[item["id"]] = {k: v for k, v in item.items() if k != "id"}
        self._trim()

    def prune(self, cutoff: float) -> int:
        """Drop the messages that ended before `cutoff` (seconds). A message that still shows
        stays however old it is."""
        old = [
            key
            for key, item in self._items.items()
            if item.get("ended") and (_stamp(item["ended"]) or 0) < cutoff
        ]
        for key in old:
            del self._items[key]
        return len(old)

    def clear_ended(self) -> None:
        for key in [k for k, item in self._items.items() if item.get("ended")]:
            del self._items[key]
        self.changed()

    def __len__(self) -> int:
        return len(self._items)

    def resize(self, size: int) -> None:
        self._size = max(1, size)
        self._trim()

    def seen(
        self,
        message_id: str,
        info: dict[str, Any],
        appeared: str | None = None,
        restored: bool = False,
    ) -> None:
        """Add a message, or refresh one that is listed (its ended state is cleared). A message
        that comes back from the history store keeps its place (`restored`).

        `created_at` marks where the history of the shown appearance starts. A watch rule or a
        recurring condition keeps one message for every time it shows, so `appeared` replaces its
        creation time when it is new here or comes back after it ended."""
        known = self._items.get(message_id, {}) if restored else self._items.pop(message_id, {})
        if known and not known.get("ended"):
            info = {**info, "created_at": known.get("created_at", info.get("created_at"))}
        elif appeared:
            info = {**info, "created_at": appeared}
        self._items[message_id] = {**known, **info, "ended": None, "reason": None}
        self._trim()
        self.changed()

    def viewer(self, message_id: str, person: str | None) -> None:
        """Who got a message, for their own message list (D-338). None: everyone."""
        item = self._items.get(message_id)
        if item is None or ("viewers" in item and item["viewers"] is None):
            return
        viewers = item.get("viewers", [])
        if person is None:
            item["viewers"] = None
        elif person not in viewers:
            item["viewers"] = [*viewers, person]
        else:
            return
        self.changed()

    def members(
        self, message_id: str, members: list[dict[str, Any]], viewers: list[str] | None
    ) -> None:
        """The messages a summary lists, in full, for its details in the Message Log. A summary
        with a personal message keeps no text of its own either (D-279)."""
        if (item := self._items.get(message_id)) is not None:
            item["members"] = members
            item["viewers"] = viewers
            if any(m.get("private") for m in members):
                item["message"] = ""
            self.changed()

    def audiences(self, message_id: str, keys: list[str]) -> None:
        """The audiences a message was sent to, for the Message Log filter (D-227)."""
        if (item := self._items.get(message_id)) is not None:
            item["audiences"] = list(dict.fromkeys([*item.get("audiences", []), *keys]))
            self.changed()

    def ended(self, message_id: str, when: str, reason: str | None) -> None:
        if (item := self._items.get(message_id)) is not None:
            item["ended"], item["reason"] = when, reason
            self.changed()

    def listed(self) -> list[dict[str, Any]]:
        return [dict(item, id=key) for key, item in reversed(self._items.items())]

    def _trim(self) -> None:
        while len(self._items) > self._size:
            self._items.popitem(last=False)
