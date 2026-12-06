"""Report evidence gaps and arithmetic findings without adjudicating liability."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation

from .contract import (
    BILLING_ROLES,
    CERTS,
    DISPUTE_FIELDS,
    EFFECTIVE_DATE,
    EVENT_KINDS,
    IDENTIFIERS,
    RATE_FIELDS,
    RULES,
    TIMING_FIELDS,
    Row,
    Table,
    iso_date,
    read_dates,
    valid_container,
    whole_number,
)
from .measure import ANCHORS, MODEL_LIMIT, DayBasis, Policy, Span, Window, elapsed, replay


@dataclass(frozen=True)
class Finding:
    rule: str
    file: str
    line: int
    field: str
    detail: str
    section: str

    @property
    def severity(self) -> str:
        return RULES[self.rule].severity


@dataclass
class Result:
    invoices: Table
    events: Table
    as_of: date
    findings: list[Finding] = field(default_factory=list)
    spans: dict[int, list[Span]] = field(default_factory=dict)
    windows: dict[int, Window] = field(default_factory=dict)

    def add(
        self, rule: str, table: Table, row: Row, key: str, detail: str, section: str = ""
    ) -> None:
        self.findings.append(
            Finding(rule, table.name, row.line, key, detail, section or RULES[rule].section)
        )

    @property
    def has_errors(self) -> bool:
        return any(item.severity == "error" for item in self.findings)


def money(value: str) -> Decimal | None:
    if not re.fullmatch(r"[0-9]{1,12}(\.[0-9]{1,2})?", value):
        return None
    try:
        return Decimal(value)
    except InvalidOperation:
        return None


def rates(value: str) -> dict[date, Decimal] | None:
    result: dict[date, Decimal] = {}
    for part in value.split("|"):
        key, separator, amount = part.partition("=")
        day, number = iso_date(key), money(amount)
        if not separator or day is None or number is None or day in result:
            return None
        result[day] = number
    return result


def required(result: Result, row: Row, code: str, fields: tuple[tuple[str, str], ...]) -> None:
    for key, section in fields:
        if not row[key]:
            result.add(
                code,
                result.invoices,
                row,
                key,
                "Normalized invoice field is empty; verify the original invoice and attachments.",
                section,
            )


def in_scope(row: Row) -> bool:
    issued = iso_date(row["issued_on"]) or iso_date(row["invoice_date"])
    return (
        row["billing_role"] in {"VOCC", "MTO", "NVOCC"}
        and row["billed_role"] in BILLING_ROLES - {"UNKNOWN"}
        and not (row["billing_role"] in {"VOCC", "MTO"} and row["billed_role"] in {"VOCC", "MTO"})
        and issued is not None
        and issued >= EFFECTIVE_DATE
    )


def invoice_values(result: Result, row: Row) -> None:
    basic = ("invoice_id", "movement_id", "billing_party", "billed_party", "data_status")
    for key in basic:
        if not row[key]:
            result.add("DD-001", result.invoices, row, key, "Contract field is empty.")
    enums = {
        "billing_role": BILLING_ROLES,
        "billed_role": BILLING_ROLES,
        "direction": {"import", "export"},
        "fee": {"demurrage", "detention"},
        "corrected_recipient": {"yes", "no", "unknown"},
        "data_status": {"SYNTHETIC", "PRIVATE"},
    }
    for key, choices in enums.items():
        if row[key] not in choices:
            result.add("DD-001", result.invoices, row, key, "Value is outside the declared enum.")
    if not in_scope(row):
        result.add(
            "DD-022",
            result.invoices,
            row,
            "scope",
            "Scope is excluded or unconfirmed, or the recorded issue date precedes May 28, 2024. "
            "Regulatory tests and measurements are withheld for this row.",
        )
        return
    required(result, row, "DD-002", IDENTIFIERS)
    required(result, row, "DD-003", TIMING_FIELDS)
    required(result, row, "DD-004", RATE_FIELDS)
    required(result, row, "DD-005", DISPUTE_FIELDS)
    required(result, row, "DD-006", CERTS)
    if row["direction"] == "import":
        required(result, row, "DD-002", (("ports_of_discharge", "541.6(a)(3)"),))
        required(result, row, "DD-003", (("availability_on", "541.6(b)(6)"),))
    if row["direction"] == "export":
        required(result, row, "DD-003", (("earliest_return_on", "541.6(b)(7)"),))
    if row["container_id"] and not valid_container(row["container_id"]):
        result.add(
            "DD-002",
            result.invoices,
            row,
            "container_id",
            "Container format or ISO 6346 check digit needs review.",
            "541.6(a)(2)",
        )
    for key in row.values:
        if key.endswith(("_date", "_on", "_deadline")) or key in {"free_start", "free_end"}:
            if row[key] and iso_date(row[key]) is None:
                result.add("DD-003", result.invoices, row, key, "Expected a real YYYY-MM-DD date.")
    for numeric_field in ("request_days_from_issue", "response_days_from_receipt"):
        if row[numeric_field] and whole_number(row[numeric_field]) is None:
            result.add(
                "DD-001",
                result.invoices,
                row,
                numeric_field,
                "Expected a nonnegative integer or an empty value for manual review.",
            )
    if row["free_days_allowed"] and whole_number(row["free_days_allowed"]) is None:
        result.add(
            "DD-003", result.invoices, row, "free_days_allowed", "Expected a nonnegative integer."
        )
    charged = read_dates(row["charged_dates"])
    if charged is None:
        result.add(
            "DD-003",
            result.invoices,
            row,
            "charged_dates",
            "Expected distinct civil dates separated by |.",
        )
    total, daily_rates = money(row["invoice_total"]), rates(row["specific_rates"])
    if row["invoice_total"] and total is None:
        result.add("DD-004", result.invoices, row, "invoice_total", "Expected nonnegative money.")
    if row["specific_rates"] and (daily_rates is None or set(daily_rates) != set(charged or ())):
        result.add(
            "DD-004",
            result.invoices,
            row,
            "specific_rates",
            "Supply one date=rate entry per billed date, including each tier.",
        )
    if not re.fullmatch("[A-Z]{3}", row["currency"]):
        result.add(
            "DD-001", result.invoices, row, "currency", "Expected a three-letter currency code."
        )
    pairs = (
        ("free_start", "free_end"),
        ("invoice_date", "due_date"),
        ("upstream_issued_on", "upstream_received_on"),
        ("upstream_issued_on", "issued_on"),
        ("request_received_on", "response_attempted_on"),
        ("request_received_on", "agreed_response_deadline"),
    )
    for left, right in pairs:
        start, end = iso_date(row[left]), iso_date(row[right])
        if start is not None and end is not None and end < start:
            result.add("DD-008", result.invoices, row, right, f"{right} precedes {left}.")
    issued = iso_date(row["issued_on"])
    if issued is not None and charged and issued < max(charged):
        result.add("DD-008", result.invoices, row, "issued_on", "Issuance precedes a billed date.")


def issuance(result: Result, row: Row) -> None:
    charged = read_dates(row["charged_dates"])
    issued = iso_date(row["issued_on"])
    last = max(charged) if charged else None
    last_lag = elapsed(
        "invoice_lag", "last charged date", "invoice_date", last, iso_date(row["invoice_date"])
    )
    correction_lag = elapsed(
        "corrected_issuance_clock", "last charged date", "issued_on", last, issued
    )
    result.spans[row.line] = [last_lag]
    nvocc = row["billing_role"] == "NVOCC"
    anchor = iso_date(row["upstream_issued_on"]) if nvocc else last
    span = elapsed(
        "issuance_clock",
        "upstream_issued_on" if nvocc else "last charged date",
        "issued_on",
        anchor,
        issued,
    )
    result.spans[row.line].append(span)
    code = "DD-010" if nvocc else "DD-009"
    if span.days is None:
        result.add("DD-012", result.invoices, row, "issued_on", span.exclusion)
    elif span.days > 30:
        result.add(
            code,
            result.invoices,
            row,
            "issued_on",
            f"Recorded issuance interval is {span.days} calendar days; threshold is 30.",
        )
    if row["corrected_recipient"] == "yes":
        result.spans[row.line].append(correction_lag)
        if correction_lag.days is None:
            result.add(
                "DD-012",
                result.invoices,
                row,
                "corrected_recipient",
                "Correction requires the last charge date and corrected issue date.",
                "541.7(d)",
            )
        elif correction_lag.days > 30:
            result.add(
                "DD-011",
                result.invoices,
                row,
                "corrected_recipient",
                f"Recorded correction interval is {correction_lag.days} calendar days.",
            )
    if row["corrected_recipient"] == "unknown":
        result.add(
            "DD-012",
            result.invoices,
            row,
            "corrected_recipient",
            "Confirm whether this invoice corrects its recipient.",
            "541.7(d)",
        )


def disputes(result: Result, row: Row) -> None:
    issued = iso_date(row["issued_on"])
    deadline = iso_date(row["request_deadline"])
    request_days = whole_number(row["request_days_from_issue"])
    if request_days is not None and request_days < 30:
        result.add(
            "DD-013",
            result.invoices,
            row,
            "request_days_from_issue",
            "Normalized request terms allow fewer than 30 calendar days.",
        )
    if issued is not None and deadline is not None:
        if (deadline - issued).days < 30:
            result.add(
                "DD-013",
                result.invoices,
                row,
                "request_deadline",
                "Recorded request deadline is fewer than 30 calendar days after issuance.",
            )
    elif request_days is None:
        result.add(
            "DD-015",
            result.invoices,
            row,
            "request_deadline",
            "Request terms require manual review or a verified deadline.",
        )
    response_days = whole_number(row["response_days_from_receipt"])
    agreed = iso_date(row["agreed_response_deadline"])
    if response_days is not None and response_days > 30 and agreed is None:
        result.add(
            "DD-014",
            result.invoices,
            row,
            "response_days_from_receipt",
            "Response terms exceed 30 days; check the record of mutual agreement.",
        )
    received, attempted = (
        iso_date(row["request_received_on"]),
        iso_date(row["response_attempted_on"]),
    )
    if received is not None:
        allowed = agreed or date.fromordinal(min(date.max.toordinal(), received.toordinal() + 30))
        if (attempted or result.as_of) > allowed:
            result.add(
                "DD-014",
                result.invoices,
                row,
                "response_attempted_on",
                "No timely attempt is recorded against receipt and the applicable deadline. "
                "Check correspondence and any mutual agreement.",
            )
    else:
        result.add(
            "DD-015",
            result.invoices,
            row,
            "request_received_on",
            "No request receipt recorded; response attempt interval is unmeasured.",
        )
    if row["nvocc_notice_on"]:
        original = iso_date(row["upstream_request_deadline"])
        extended = iso_date(row["nvocc_dispute_deadline"])
        if original is None or extended is None:
            result.add(
                "DD-015",
                result.invoices,
                row,
                "nvocc_dispute_deadline",
                "Confirm upstream original deadline and additional 30-day extension.",
                "541.7(c)",
            )
        elif (extended - original).days < 30:
            result.add(
                "DD-016",
                result.invoices,
                row,
                "nvocc_dispute_deadline",
                "Recorded extended deadline adds fewer than 30 calendar days.",
            )


EventKey = tuple[str, str, str]


def event_index(result: Result) -> dict[EventKey, date]:
    groups: dict[EventKey, list[Row]] = defaultdict(list)
    for row in result.events.rows:
        key = row["movement_id"], row["container_id"], row["event"]
        groups[key].append(row)
        valid = (
            row["movement_id"]
            and valid_container(row["container_id"])
            and row["event"] in EVENT_KINDS
            and iso_date(row["event_date"]) is not None
            and row["source_ref"]
            and row["data_status"] in {"SYNTHETIC", "PRIVATE"}
        )
        if not valid:
            result.add("DD-017", result.events, row, "event", "Event field is missing or invalid.")
    index: dict[EventKey, date] = {}
    for key, group in groups.items():
        if len(group) != 1:
            for row in group:
                result.add(
                    "DD-017",
                    result.events,
                    row,
                    "event",
                    "Repeated milestone for this movement and container. "
                    "Select evidence explicitly.",
                )
            continue
        row = group[0]
        day = iso_date(row["event_date"])
        if day is not None and not any(
            item.file == result.events.name and item.line == row.line and item.rule == "DD-017"
            for item in result.findings
        ):
            index[key] = day
    return index


def event_clock(result: Result, row: Row, index: dict[EventKey, date]) -> None:
    prefix = row["movement_id"], row["container_id"]
    for field_name, event_name in (
        ("availability_on", "available"),
        ("earliest_return_on", "earliest_return"),
    ):
        observed = index.get((*prefix, event_name))
        stated = iso_date(row[field_name])
        if observed is not None and stated is not None and observed != stated:
            result.add(
                "DD-021",
                result.invoices,
                row,
                field_name,
                f"Invoice date and {event_name} event date differ.",
            )
    anchors = ANCHORS.get((row["direction"], row["fee"]))
    if anchors is None:
        return
    start, end = (index.get((*prefix, event)) for event in anchors)
    if start is None or end is None:
        result.add(
            "DD-018",
            result.invoices,
            row,
            "events",
            f"Requires unique usable {anchors[0]} and {anchors[1]} milestones.",
        )
        return
    if end < start:
        result.add(
            "DD-008",
            result.invoices,
            row,
            "events",
            f"The {anchors[1]} event precedes {anchors[0]}.",
        )
        return
    allowance = whole_number(row["policy_free_days"])
    closed = read_dates(row["closed_dates"])
    if (
        not row["policy_ref"]
        or allowance is None
        or allowance > MODEL_LIMIT
        or row["day_basis"] not in {"calendar", "business"}
        or row["start_offset"] not in {"0", "1"}
        or row["include_end_day"] not in {"yes", "no"}
        or closed is None
        or row["billing_coverage"] not in {"complete", "partial"}
    ):
        result.add(
            "DD-023",
            result.invoices,
            row,
            "policy",
            "Supply a cited policy, day basis, allowance, closures and boundary choices.",
        )
        return
    basis: DayBasis = "calendar" if row["day_basis"] == "calendar" else "business"
    policy = Policy(
        basis,
        allowance,
        int(row["start_offset"]),
        row["include_end_day"] == "yes",
        frozenset(closed),
    )
    try:
        window = replay(start, end, policy)
    except ValueError as exc:
        result.add("DD-023", result.invoices, row, "events", str(exc))
        return
    result.windows[row.line] = window
    result.spans[row.line].extend(window.spans())
    expected_start = window.free_dates[0] if window.free_dates else window.counting_start
    expected_end = window.free_dates[-1] if window.free_dates else window.counting_start
    if whole_number(row["free_days_allowed"]) != allowance or (
        allowance > 0
        and (
            iso_date(row["free_start"]) != expected_start
            or iso_date(row["free_end"]) != expected_end
        )
    ):
        result.add(
            "DD-019",
            result.invoices,
            row,
            "free_time",
            "Invoice free-time fields differ from event replay under the supplied policy.",
        )
    charged = read_dates(row["charged_dates"])
    expected = set(window.candidate_dates)
    actual = set(charged or ())
    different = (
        actual != expected if row["billing_coverage"] == "complete" else not actual <= expected
    )
    if charged is not None and different:
        result.add(
            "DD-020",
            result.invoices,
            row,
            "charged_dates",
            "Billed dates and modeled eligible dates differ. "
            "Review closures, exemptions and policy.",
        )


def duplicates_and_totals(result: Result) -> None:
    counts = Counter(
        (row["invoice_id"], row["container_id"], row["fee"]) for row in result.invoices.rows
    )
    invoices: dict[str, list[Row]] = defaultdict(list)
    for row in result.invoices.rows:
        invoices[row["invoice_id"]].append(row)
        if counts[row["invoice_id"], row["container_id"], row["fee"]] > 1:
            result.add(
                "DD-007", result.invoices, row, "invoice_id", "Repeated invoice/container/fee key."
            )
    consistent = (
        "billing_party",
        "billed_party",
        "billing_role",
        "billed_role",
        "invoice_date",
        "due_date",
        "issued_on",
        "invoice_total",
        "currency",
    )
    for group in invoices.values():
        if not all(in_scope(row) for row in group):
            continue
        disagreement = any(len({row[key] for row in group}) != 1 for key in consistent)
        for row in group:
            if disagreement:
                result.add(
                    "DD-007",
                    result.invoices,
                    row,
                    "invoice_id",
                    "Invoice-level values disagree across its rows.",
                )
        amounts = [rates(row["specific_rates"]) for row in group]
        billed = [read_dates(row["charged_dates"]) for row in group]
        if disagreement or any(value is None for value in amounts + billed):
            continue
        if any(
            set(amount or {}) != set(days or ())
            for amount, days in zip(amounts, billed, strict=True)
        ):
            continue
        total = money(group[0]["invoice_total"])
        computed = sum((sum((amount or {}).values(), Decimal(0)) for amount in amounts), Decimal(0))
        if total is not None and computed != total:
            for row in group:
                result.add(
                    "DD-024",
                    result.invoices,
                    row,
                    "invoice_total",
                    "Invoice total differs from the sum of date-specific rates across its rows.",
                )


def check(invoices: Table, events: Table, as_of: date) -> Result:
    result = Result(invoices, events, as_of)
    index = event_index(result)
    for row in invoices.rows:
        invoice_values(result, row)
        if in_scope(row):
            issuance(result, row)
            disputes(result, row)
            event_clock(result, row, index)
    duplicates_and_totals(result)
    result.findings.sort(key=lambda item: (item.file, item.line, item.rule, item.field))
    return result
