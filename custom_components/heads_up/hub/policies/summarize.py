"""Summarize: hold matching messages and send one summary per recipient and channel (D-105, D-113).

This module has the pure parts: when the next summary is due and what it says. The engine holds
the messages and sends the summaries.
"""

from __future__ import annotations

from datetime import datetime, time, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from ...const import SEVERITIES, SUMMARY_MAX_LISTED
from ..ledger import HeldMessage
from .models import Policy

TEXT: dict[str, dict[str, str]] = {
    "title_one": {
        "en": "Summary: 1 message",
        "de": "Zusammenfassung: 1 Meldung",
        "fr": "Résumé : 1 message",
        "es": "Resumen: 1 mensaje",
    },
    "title_many": {
        "en": "Summary: {n} messages",
        "de": "Zusammenfassung: {n} Meldungen",
        "fr": "Résumé : {n} messages",
        "es": "Resumen: {n} mensajes",
    },
    "resolved": {"en": "(resolved)", "de": "(erledigt)", "fr": "(résolu)", "es": "(resuelto)"},
    "more": {
        "en": "and {n} more",
        "de": "und {n} weitere",
        "fr": "et {n} autres",
        "es": "y {n} más",
    },
}
MAX_LINE = 160  # one message in a list
MAX_SINGLE = 1000  # the text of the only message of a summary


def _text(key: str, language: str) -> str:
    table = TEXT[key]
    return table.get(language, table["en"])


def holds(policy: Policy, passes: bool) -> bool:
    """A message a band entry fits is not collected, unless the policy holds it anyway (D-235)."""
    return policy.holds_anyway or not passes


def next_due(policy: Policy, now: datetime) -> datetime:
    """When the next summary is due: `summary_every` minutes from now, or the next occurrence of
    `summary_at` on the local clock."""
    if policy.summary_at:
        at = dt_util.parse_time(policy.summary_at)
        assert at is not None
        local = dt_util.as_local(now)
        day = local.date()
        due = datetime.combine(day, at, tzinfo=local.tzinfo)
        if due <= local:
            due = datetime.combine(day + timedelta(days=1), at, tzinfo=local.tzinfo)
        return dt_util.as_utc(due)
    return now + timedelta(minutes=policy.summary_every)


def highest(severities: list[str]) -> str:
    return max(severities, key=SEVERITIES.index)


def _cut(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _line(entry: HeldMessage) -> str:
    """Title and text of a message on one line; one of them when that is all it has."""
    title, text = (" ".join((part or "").split()) for part in (entry.title, entry.message))
    return _cut(f"{title}: {text}" if title and text and title != text else title or text, MAX_LINE)


def build(entries: list[HeldMessage], language: str) -> tuple[str, str, str]:
    """Title, text and severity of one summary. A single message is shown as itself; several
    are counted and listed with title and text, resolved ones marked, cut at ten."""
    ordered = sorted(entries, key=lambda e: e.held_at)
    n = len(ordered)
    title = _text("title_one", language) if n == 1 else _text("title_many", language).format(n=n)
    marks = [f" {_text('resolved', language)}" if e.resolved else "" for e in ordered]
    severity = highest([e.severity for e in ordered])
    # A personal message keeps its title out of the summary's title, which the log records.
    if n == 1 and not ordered[0].private:
        only = ordered[0]
        text = _cut(only.message.strip(), MAX_SINGLE)
        return (only.title or "").strip() or title, text + marks[0], severity
    lines = [
        f"• {_line(e)}{mark}" for e, mark in zip(ordered[:SUMMARY_MAX_LISTED], marks, strict=False)
    ]
    if n > SUMMARY_MAX_LISTED:
        lines.append(_text("more", language).format(n=n - SUMMARY_MAX_LISTED))
    return title, "\n".join(lines), severity


def check(data: dict[str, Any]) -> dict[str, str]:
    errors: dict[str, str] = {}
    if data.get("summary_at"):
        if dt_util.parse_time(str(data["summary_at"])) is None:
            errors["summary_at"] = "time_invalid"
    elif int(data.get("summary_every") or 0) < 1:
        errors["summary_every"] = "every_required"
    return errors


__all__ = ["TEXT", "build", "check", "highest", "holds", "next_due", "time"]
