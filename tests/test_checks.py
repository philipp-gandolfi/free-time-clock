"""SYNTHETIC boundary, scope and evidence regression cases."""

from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from free_time_clock.check import check
from free_time_clock.contract import EVENT_FIELDS, INVOICE_FIELDS, Row, Table, read_table

ROOT = Path(__file__).resolve().parents[1]
AS_OF = date(2026, 12, 6)


@pytest.fixture
def data():
    return (
        read_table(ROOT / "examples/invoices.csv", INVOICE_FIELDS),
        read_table(ROOT / "examples/events.csv", EVENT_FIELDS),
    )


def changed(data, changes):
    invoices, events = data
    row = invoices.rows[0]
    updated = Row(row.line, {**row.values, **changes})
    return Table(invoices.name, (updated,), True), events


def codes(result):
    return {item.rule for item in result.findings}


def test_examples(data):
    result = check(*data, AS_OF)
    assert not result.has_errors
    assert len(result.windows) == 3
    assert [span.days for span in result.spans[3]][:2] == [24, 24]


@pytest.mark.parametrize(
    ("changes", "rule"),
    [
        ({"movement_id": ""}, "DD-001"),
        ({"bills_of_lading": ""}, "DD-002"),
        ({"billed_party_basis": ""}, "DD-002"),
        ({"container_id": "QZVU0000010"}, "DD-002"),
        ({"due_date": ""}, "DD-003"),
        ({"invoice_date": "2026-02-29"}, "DD-003"),
        ({"free_days_allowed": "-1"}, "DD-003"),
        ({"charged_dates": "2026-11-05|2026-11-05"}, "DD-003"),
        ({"invoice_total": "NaN"}, "DD-004"),
        ({"specific_rates": "2026-11-05=100"}, "DD-004"),
        ({"rate_reference": ""}, "DD-004"),
        ({"dispute_instructions": ""}, "DD-005"),
        ({"request_terms": ""}, "DD-005"),
        ({"cert_performance": ""}, "DD-006"),
        ({"free_end": "2026-10-01"}, "DD-008"),
        ({"issued_on": "2026-12-07"}, "DD-009"),
        (
            {
                "billing_role": "NVOCC",
                "upstream_issued_on": "2026-11-01",
                "issued_on": "2026-12-02",
            },
            "DD-010",
        ),
        ({"corrected_recipient": "yes", "issued_on": "2026-12-07"}, "DD-011"),
        ({"issued_on": ""}, "DD-012"),
        ({"request_days_from_issue": "29"}, "DD-013"),
        ({"request_deadline": "2026-12-29"}, "DD-013"),
        ({"response_days_from_receipt": "31"}, "DD-014"),
        ({"request_received_on": "2026-11-01"}, "DD-014"),
        ({"request_received_on": ""}, "DD-015"),
        (
            {
                "nvocc_notice_on": "2026-11-30",
                "upstream_request_deadline": "2026-12-01",
                "nvocc_dispute_deadline": "2026-12-30",
            },
            "DD-016",
        ),
        ({"free_days_allowed": "5"}, "DD-019"),
        ({"charged_dates": "2026-11-04|2026-11-05"}, "DD-020"),
        ({"availability_on": "2026-11-02"}, "DD-021"),
        ({"policy_ref": ""}, "DD-023"),
        ({"invoice_total": "251.00"}, "DD-024"),
    ],
)
def test_findings(data, changes, rule):
    assert rule in codes(check(*changed(data, changes), AS_OF))


@pytest.mark.parametrize("days,expected", [(29, False), (30, False), (31, True)])
def test_direct_30_day_boundary(data, days, expected):
    issue = date.fromordinal(date(2026, 11, 6).toordinal() + days)
    value = check(*changed(data, {"issued_on": str(issue)}), AS_OF)
    assert ("DD-009" in codes(value)) is expected


def test_nvocc_uses_upstream_issuance_not_receipt(data):
    value = check(
        *changed(
            data,
            {
                "billing_role": "NVOCC",
                "upstream_issued_on": "2026-11-06",
                "upstream_received_on": "2026-11-20",
                "issued_on": "2026-12-07",
            },
        ),
        AS_OF,
    )
    assert "DD-010" in codes(value)
    assert value.spans[3][1].days == 31


@pytest.mark.parametrize(
    "changes",
    [
        {"billing_role": "MTO", "billed_role": "VOCC"},
        {"billing_role": "VOCC", "billed_role": "MTO"},
        {"billing_role": "OTHER"},
        {"billed_role": "UNKNOWN"},
        {"issued_on": "2024-05-27"},
    ],
)
def test_scope_withholds_regulatory_checks(data, changes):
    value = check(*changed(data, {**changes, "bills_of_lading": ""}), AS_OF)
    assert codes(value) == {"DD-022"}
    assert value.spans == {}


def test_response_attempt_and_agreement(data):
    value = check(
        *changed(
            data,
            {
                "request_received_on": "2026-11-01",
                "response_attempted_on": "2026-12-02",
                "agreed_response_deadline": "2026-12-03",
            },
        ),
        AS_OF,
    )
    assert "DD-014" not in codes(value)


def test_duplicate_invoice_marks_all_rows(data):
    invoices, events = changed(data, {})
    duplicate = Row(10, invoices.rows[0].values.copy())
    value = check(replace(invoices, rows=(*invoices.rows, duplicate)), events, AS_OF)
    assert {item.line for item in value.findings if item.rule == "DD-007"} == {3, 10}


def test_duplicate_event_withholds_endpoint(data):
    invoices, events = changed(data, {})
    duplicate = Row(20, events.rows[0].values.copy())
    value = check(invoices, replace(events, rows=(*events.rows, duplicate)), AS_OF)
    assert {item.line for item in value.findings if item.rule == "DD-017"} == {3, 20}
    assert "DD-018" in codes(value)
    assert value.windows == {}


def test_invalid_event_withholds_endpoint(data):
    invoices, events = changed(data, {})
    bad = Row(3, {**events.rows[0].values, "source_ref": ""})
    value = check(invoices, replace(events, rows=(bad, *events.rows[1:])), AS_OF)
    assert {"DD-017", "DD-018"} <= codes(value)


def test_partial_billing_permits_subset(data):
    value = check(
        *changed(
            data,
            {
                "charged_dates": "2026-11-05",
                "specific_rates": "2026-11-05=100",
                "invoice_total": "100",
                "billing_coverage": "partial",
            },
        ),
        AS_OF,
    )
    assert "DD-020" not in codes(value)


def test_multirow_total_and_consistency(data):
    invoices, events = changed(data, {"invoice_total": "500.00"})
    other = Row(4, {**invoices.rows[0].values, "container_id": "QZVU0000020"})
    value = check(replace(invoices, rows=(*invoices.rows, other)), events, AS_OF)
    assert "DD-024" not in codes(value)
    other = Row(4, {**other.values, "currency": "EUR"})
    value = check(replace(invoices, rows=(*invoices.rows, other)), events, AS_OF)
    assert {item.line for item in value.findings if item.rule == "DD-007"} == {3, 4}


def test_event_order_and_bad_normalized_term(data):
    invoices, events = changed(data, {"request_days_from_issue": "thirty"})
    updated = Row(4, {**events.rows[1].values, "event_date": "2026-10-31"})
    value = check(
        invoices, replace(events, rows=(events.rows[0], updated, *events.rows[2:])), AS_OF
    )
    assert {"DD-001", "DD-008"} <= codes(value)
    assert value.windows == {}
