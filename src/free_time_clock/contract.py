"""CSV input, regulatory field references, and the shared rule register."""

from __future__ import annotations

import csv
import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Literal, TextIO

EFFECTIVE_DATE = date(2024, 5, 28)
CFR = "https://www.ecfr.gov/current/title-46/chapter-IV/subchapter-B/part-541"
Severity = Literal["error", "warning", "info"]
BILLING_ROLES = frozenset({"VOCC", "MTO", "NVOCC", "OTHER", "UNKNOWN"})
EVENT_KINDS = frozenset(
    {
        "discharge",
        "available",
        "pickup",
        "customer_delivery",
        "empty_return",
        "empty_release",
        "earliest_return",
        "full_return",
        "vessel_load",
    }
)
INVOICE_FIELDS = (
    "invoice_id",
    "movement_id",
    "billing_party",
    "billing_role",
    "billed_party",
    "billed_role",
    "container_id",
    "direction",
    "fee",
    "bills_of_lading",
    "ports_of_discharge",
    "billed_party_basis",
    "invoice_date",
    "due_date",
    "free_days_allowed",
    "free_start",
    "free_end",
    "availability_on",
    "earliest_return_on",
    "charged_dates",
    "invoice_total",
    "currency",
    "rate_reference",
    "specific_rates",
    "dispute_contact",
    "dispute_instructions",
    "request_terms",
    "response_terms",
    "cert_fmc_rules",
    "cert_performance",
    "issued_on",
    "upstream_issued_on",
    "upstream_received_on",
    "corrected_recipient",
    "request_days_from_issue",
    "request_deadline",
    "response_days_from_receipt",
    "request_received_on",
    "response_attempted_on",
    "agreed_response_deadline",
    "nvocc_notice_on",
    "upstream_request_deadline",
    "nvocc_dispute_deadline",
    "policy_ref",
    "policy_free_days",
    "day_basis",
    "start_offset",
    "include_end_day",
    "closed_dates",
    "billing_coverage",
    "data_status",
)
EVENT_FIELDS = (
    "movement_id",
    "container_id",
    "event",
    "event_date",
    "source_ref",
    "data_status",
)
IDENTIFIERS = (
    ("bills_of_lading", "541.6(a)(1)"),
    ("container_id", "541.6(a)(2)"),
    ("billed_party_basis", "541.6(a)(4)"),
)
TIMING_FIELDS = (
    ("invoice_date", "541.6(b)(1)"),
    ("due_date", "541.6(b)(2)"),
    ("free_days_allowed", "541.6(b)(3)"),
    ("free_start", "541.6(b)(4)"),
    ("free_end", "541.6(b)(5)"),
    ("charged_dates", "541.6(b)(8)"),
)
RATE_FIELDS = (
    ("invoice_total", "541.6(c)(1)"),
    ("rate_reference", "541.6(c)(2)"),
    ("specific_rates", "541.6(c)(3)"),
)
DISPUTE_FIELDS = (
    ("dispute_contact", "541.6(d)(1)"),
    ("dispute_instructions", "541.6(d)(2)"),
    ("request_terms", "541.6(d)(3)"),
    ("response_terms", "541.6(d)(3)"),
)
CERTS = (("cert_fmc_rules", "541.6(e)(1)"), ("cert_performance", "541.6(e)(2)"))
DATE_PATTERN = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
CONTAINER_PATTERN = r"[A-Z]{3}U[0-9]{7}"
ALPHA_VALUES = dict(
    zip(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        (number for number in range(10, 39) if number % 11),
        strict=True,
    )
)


@dataclass(frozen=True)
class Rule:
    severity: Severity
    title: str
    section: str


RULES = {
    "DD-001": Rule("error", "Invoice row cannot be identified or read", "541.2–541.3, 541.6"),
    "DD-002": Rule("error", "Invoice identifying information needs review", "541.6(a)"),
    "DD-003": Rule("error", "Invoice timing information needs review", "541.6(b)"),
    "DD-004": Rule("error", "Invoice rate information needs review", "541.6(c)"),
    "DD-005": Rule("error", "Invoice dispute information needs review", "541.6(d)"),
    "DD-006": Rule("error", "Invoice certification needs review", "541.6(e)"),
    "DD-007": Rule("error", "Invoice rows repeat or disagree", "541.6(a)–(c)"),
    "DD-008": Rule("error", "Recorded dates are out of order", "541.6(b), 541.7–541.8"),
    "DD-009": Rule("error", "Direct issuance exceeds 30 calendar days", "541.7(a)"),
    "DD-010": Rule("error", "NVOCC issuance exceeds 30 calendar days", "541.7(b)"),
    "DD-011": Rule("error", "Corrected issuance exceeds 30 calendar days", "541.7(d)"),
    "DD-012": Rule("warning", "Issuance clock lacks a verified input", "541.7(a), (b), (d)"),
    "DD-013": Rule(
        "error", "Request window is shorter than 30 calendar days", "541.6(d)(3), 541.8(a)"
    ),
    "DD-014": Rule("warning", "Response timing needs review", "541.6(d)(3), 541.8(b)"),
    "DD-015": Rule("info", "Dispute timing lacks a measurable input", "541.7(c), 541.8"),
    "DD-016": Rule("error", "NVOCC notice window is shorter than 30 calendar days", "541.7(c)"),
    "DD-017": Rule("error", "Event row is invalid or ambiguous", "541.6(b)(4)–(8)"),
    "DD-018": Rule("info", "Event clock lacks a usable endpoint", "541.6(b)(4)–(8)"),
    "DD-019": Rule(
        "warning", "Free time differs from the supplied policy model", "541.6(b)(3)–(5)"
    ),
    "DD-020": Rule("warning", "Billed dates differ from the supplied policy model", "541.6(b)(8)"),
    "DD-021": Rule("warning", "Invoice date differs from the supporting event", "541.6(b)(6)–(7)"),
    "DD-022": Rule("warning", "Part 541 scope is excluded or unconfirmed", "541.2–541.3"),
    "DD-023": Rule(
        "info", "Policy model inputs are missing or unsupported", "541.6(b)(3)–(5), (8), (c)(2)"
    ),
    "DD-024": Rule("error", "Invoice total differs from date-specific rates", "541.6(c)(1), (3)"),
}


@dataclass(frozen=True)
class Row:
    line: int
    values: dict[str, str]

    def __getitem__(self, field: str) -> str:
        return self.values[field]


@dataclass(frozen=True)
class Table:
    name: str
    rows: tuple[Row, ...]
    synthetic: bool


class InputError(ValueError):
    """Input could not be read as the declared CSV format."""


def _read_rows(stream: TextIO, name: str, fields: tuple[str, ...]) -> Table:
    preamble = 0
    marker = False
    first = stream.readline()
    while first.startswith("#"):
        marker |= first.strip() == "# SYNTHETIC"
        preamble += 1
        first = stream.readline()

    def lines() -> Iterator[str]:
        yield first
        yield from stream

    reader = csv.reader(lines(), strict=True)
    line = preamble + 1
    try:
        header = next(reader, [])
        if len(header) != len(set(header)) or set(header) != set(fields):
            missing = ", ".join(sorted(set(fields) - set(header))) or "none"
            extra = ", ".join(sorted(set(header) - set(fields))) or "none"
            raise InputError(f"{name}:{line}: invalid header (missing {missing}; extra {extra})")
        rows: list[Row] = []
        while True:
            line = preamble + reader.line_num + 1
            cells = next(reader, None)
            if cells is None:
                break
            if not cells:
                continue
            if len(cells) != len(header):
                raise InputError(f"{name}:{line}: expected {len(header)} cells, got {len(cells)}")
            rows.append(Row(line, dict(zip(header, (cell.strip() for cell in cells), strict=True))))
    except (csv.Error, UnicodeError) as exc:
        raise InputError(f"{name}:{line}: unreadable CSV ({exc})") from exc
    return Table(
        name, tuple(rows), marker or any(row["data_status"] == "SYNTHETIC" for row in rows)
    )


def read_table(path: Path, fields: tuple[str, ...]) -> Table:
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            return _read_rows(stream, path.name, fields)
    except (OSError, UnicodeError) as exc:
        raise InputError(f"{path}: {exc}") from exc


def iso_date(value: str) -> date | None:
    if re.fullmatch(DATE_PATTERN, value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return None


def read_dates(value: str) -> tuple[date, ...] | None:
    if not value:
        return ()
    days = [iso_date(item.strip()) for item in value.split("|")]
    dates = tuple(sorted(day for day in days if day is not None))
    return dates if len(dates) == len(days) == len(set(dates)) else None


def whole_number(value: str) -> int | None:
    return int(value) if re.fullmatch(r"[0-9]{1,6}", value) else None


def container_check_digit(stem: str) -> int:
    values = (
        int(char) if char.isascii() and char.isdigit() else ALPHA_VALUES[char] for char in stem
    )
    return sum(value * (1 << place) for place, value in enumerate(values)) % 11 % 10


def valid_container(value: str) -> bool:
    return bool(re.fullmatch(CONTAINER_PATTERN, value)) and int(value[-1]) == (
        container_check_digit(value[:-1])
    )
