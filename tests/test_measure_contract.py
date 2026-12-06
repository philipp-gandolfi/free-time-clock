"""SYNTHETIC shared browser vectors, property checks and contract drift tests."""

import json
from datetime import date, timedelta
from pathlib import Path

import pytest
import yaml
from hypothesis import given
from hypothesis import strategies as st
from jsonschema import Draft202012Validator, FormatChecker

from free_time_clock.contract import (
    EVENT_FIELDS,
    INVOICE_FIELDS,
    RULES,
    container_check_digit,
    read_table,
    valid_container,
)
from free_time_clock.measure import Policy, replay

ROOT = Path(__file__).resolve().parents[1]
VECTORS = json.loads((ROOT / "tests/fixtures/policy-vectors.json").read_text())["cases"]


@pytest.mark.parametrize("item", VECTORS)
def test_shared_vectors(item):
    value = replay(
        date.fromisoformat(item["start"]),
        date.fromisoformat(item["end"]),
        Policy(
            item["basis"],
            item["freeDays"],
            item["offset"],
            item["includeEnd"],
            frozenset(map(date.fromisoformat, item["closed"])),
        ),
    )
    assert list(map(str, value.free_dates)) == item["free"]
    assert list(map(str, value.candidate_dates)) == item["charges"]


@given(st.integers(0, 50), st.integers(0, 50), st.booleans())
def test_calendar_partition(duration, free_days, include_end):
    start = date(2026, 1, 1)
    value = replay(
        start,
        start + timedelta(days=duration),
        Policy("calendar", free_days, 0, include_end, frozenset()),
    )
    assert len(value.free_dates) == free_days
    assert len(value.candidate_dates) == max(0, duration + int(include_end) - free_days)
    assert not set(value.free_dates) & set(value.candidate_dates)


@given(st.integers(0, 999999))
def test_generated_container_checksum(serial):
    stem = "QZVU" + str(serial).zfill(6)
    assert valid_container(stem + str(container_check_digit(stem)))


def test_schema_and_titles():
    contract = yaml.safe_load((ROOT / "contract/free-time-clock.contract.yaml").read_text())
    readme = (ROOT / "README.md").read_text()
    for code, rule in RULES.items():
        assert contract["rules"][code]["title"] == rule.title
        assert contract["rules"][code]["severity"] == rule.severity
        assert f"| `{code}` | {rule.severity} | {rule.title} |" in readme
    for filename, fields, schema_name in [
        ("invoices.csv", INVOICE_FIELDS, "free-time-clock.schema.json"),
        ("events.csv", EVENT_FIELDS, "events.schema.json"),
    ]:
        schema = json.loads((ROOT / "contract" / schema_name).read_text())
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        table = read_table(ROOT / "examples" / filename, fields)
        for row in table.rows:
            validator.validate(row.values)


@pytest.mark.parametrize(
    "start,end,policy",
    [
        (date(2026, 1, 2), date(2026, 1, 1), Policy("calendar", 1, 0, True, frozenset())),
        (date(2026, 1, 1), date(2040, 1, 1), Policy("calendar", 1, 0, True, frozenset())),
        (date.max, date.max, Policy("calendar", 1, 1, True, frozenset())),
    ],
)
def test_unsupported_policy(start, end, policy):
    with pytest.raises(ValueError):
        replay(start, end, policy)
