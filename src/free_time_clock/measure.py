"""Measure civil dates and replay the day-counting policy supplied for a line."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

DayBasis = Literal["calendar", "business"]
MODEL_LIMIT = 3660
ANCHORS = {
    ("import", "demurrage"): ("available", "pickup"),
    ("import", "detention"): ("pickup", "empty_return"),
    ("export", "demurrage"): ("full_return", "vessel_load"),
    ("export", "detention"): ("empty_release", "full_return"),
}


@dataclass(frozen=True)
class Span:
    name: str
    start_field: str
    end_field: str
    start: date | None
    end: date | None
    basis: str
    days: int | None
    exclusion: str = ""


def elapsed(
    name: str,
    start_field: str,
    end_field: str,
    start: date | None,
    end: date | None,
) -> Span:
    if start is None or end is None:
        return Span(
            name, start_field, end_field, start, end, "calendar", None, "Missing or invalid date"
        )
    if end < start:
        return Span(
            name, start_field, end_field, start, end, "calendar", None, "Dates out of order"
        )
    return Span(name, start_field, end_field, start, end, "calendar", (end - start).days)


@dataclass(frozen=True)
class Policy:
    basis: DayBasis
    free_days: int
    start_offset: int
    include_end_day: bool
    closed: frozenset[date]


@dataclass(frozen=True)
class Window:
    start_event: date
    end_event: date
    counting_start: date
    end_included: bool
    basis: DayBasis
    free_dates: tuple[date, ...]
    candidate_dates: tuple[date, ...]

    def spans(self) -> tuple[Span, Span]:
        label = "counting_start"
        free_start = self.free_dates[0] if self.free_dates else self.counting_start
        free_end = self.free_dates[-1] if self.free_dates else self.counting_start
        after_free = (
            date.fromordinal(free_end.toordinal() + 1)
            if self.free_dates and free_end < date.max
            else self.counting_start
        )
        # A returned container can have zero charge days even if unused free days remain.
        candidate_start = min(after_free, self.end_event)
        return (
            Span(
                "free_time",
                "first eligible free date or counting start",
                "last eligible free date or counting start",
                free_start,
                free_end,
                self.basis,
                len(self.free_dates),
            ),
            Span(
                "chargeable_days",
                label + " after free time, capped at end event",
                "closing event",
                candidate_start,
                self.end_event,
                self.basis,
                len(self.candidate_dates),
            ),
        )


def replay(start: date, end: date, policy: Policy) -> Window:
    """Count eligible days. Free time can run past the closing event."""
    if not 0 <= policy.free_days <= MODEL_LIMIT or policy.start_offset not in {0, 1}:
        raise ValueError("Unsupported allowance or start offset")
    if not 0 <= (end - start).days <= MODEL_LIMIT:
        raise ValueError("Closing event precedes the opening event or exceeds the model horizon")
    first = start.toordinal() + policy.start_offset
    if first > date.max.toordinal():
        raise ValueError("Counting start falls outside the supported date range")
    last_charge_candidate = end.toordinal() - (not policy.include_end_day)
    horizon = min(date.max.toordinal(), first + MODEL_LIMIT)
    if last_charge_candidate > horizon:
        raise ValueError("Closing event exceeds the model horizon")
    free: list[date] = []
    charged: list[date] = []
    for ordinal in range(first, horizon + 1):
        if ordinal > last_charge_candidate and len(free) == policy.free_days:
            break
        day = date.fromordinal(ordinal)
        if day in policy.closed or (policy.basis == "business" and day.weekday() >= 5):
            continue
        if len(free) < policy.free_days:
            free.append(day)
        else:
            charged.append(day)
    if len(free) != policy.free_days:
        raise ValueError("The supplied allowance cannot be reached within the model horizon")
    return Window(
        start,
        end,
        date.fromordinal(first),
        policy.include_end_day,
        policy.basis,
        tuple(free),
        tuple(charged),
    )
