"""Condition operators shared by the action schema, watch rules and the manager (DESIGN §18)."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from math import isfinite
from typing import Any, Final

from homeassistant.util import dt as dt_util

OPERATORS: Final = (
    "equals",
    "not_equals",
    "above",
    "below",
    "between",
    "contains",
    "not_contains",
    "empty",
    "not_empty",
    "older_than",
)
DEFAULT_OPERATOR: Final = "equals"
_NUMERIC_COUNT: Final = {"above": 1, "below": 1, "between": 2}
# Operators that look at the value only; a `state` given with them is ignored (D-068).
NO_STATE_OPERATORS: Final = ("empty", "not_empty")
# `older_than` compares the age of a timestamp; its state is that age in seconds (D-326).
OLDER_THAN: Final = "older_than"
MIN_AGE_SECONDS: Final = 60
MAX_AGE_SECONDS: Final = 365 * 24 * 3600
# ISO 8601 with a date written with dashes: a bare number is not a timestamp.
_TIMESTAMP: Final = re.compile(r"^\s*\d{4}-\d{2}-\d{2}")


def _number(text: str) -> float | None:
    try:
        number = float(text)
    except ValueError:
        return None
    return number if isfinite(number) else None


def check_state(operator: str, states: Sequence[str]) -> str | None:
    """Return an error code if `states` does not fit `operator`, else None."""
    if operator == OLDER_THAN:
        age = _number(states[0]) if len(states) == 1 else None
        if age is None or not MIN_AGE_SECONDS <= age <= MAX_AGE_SECONDS:
            return "age_invalid"
    if operator in _NUMERIC_COUNT:
        if len(states) != _NUMERIC_COUNT[operator]:
            return "state_count"
        if any(_number(s) is None for s in states):
            return "state_not_numeric"
    elif operator in ("contains", "not_contains") and not states:
        return "state_required"
    return None


def due_at(condition: Mapping[str, Any], value: str | None) -> datetime | None:
    """When an `older_than` condition turns true for this value; None if it never does."""
    if condition.get("operator") != OLDER_THAN or value is None or not _TIMESTAMP.match(value):
        return None
    moment = dt_util.parse_datetime(value.strip())
    if moment is None:
        return None
    wanted = condition["state"]
    age = float(wanted if isinstance(wanted, str) else wanted[0])
    # A timestamp without an offset is read in the Home Assistant time zone.
    return dt_util.as_utc(moment) + timedelta(seconds=age)


def matches(condition: Mapping[str, Any], value: str | None) -> bool | None:
    """Evaluate a condition against the state or attribute text.

    None means there is no real value to judge (D-061): the caller leaves the result unchanged.
    """
    operator = condition.get("operator", DEFAULT_OPERATOR)
    if operator in NO_STATE_OPERATORS:
        # A missing attribute has no value, so it is empty (D-068).
        is_empty = value is None or not value.strip()
        return is_empty is (operator == "empty")
    if operator == OLDER_THAN:
        if value is None:
            return None
        due = due_at(condition, value)
        return due is not None and dt_util.utcnow() >= due
    wanted = condition["state"]
    wanted = [wanted] if isinstance(wanted, str) else list(wanted)
    if operator == "equals":
        return value in wanted
    if value is None:
        return None
    if operator == "not_equals":
        return value not in wanted
    if operator == "contains":
        return any(w in value for w in wanted)
    if operator == "not_contains":
        return not any(w in value for w in wanted)
    number = _number(value)
    if number is None:
        return None
    limits = [float(w) for w in wanted]
    if operator == "above":
        return number > limits[0]
    if operator == "below":
        return number < limits[0]
    return limits[0] <= number <= limits[1]  # between
