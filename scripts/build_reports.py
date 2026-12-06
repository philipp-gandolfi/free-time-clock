"""Rebuild deterministic SYNTHETIC reports or verify their checked-in versions."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from free_time_clock.check import check
from free_time_clock.contract import EVENT_FIELDS, INVOICE_FIELDS, read_table
from free_time_clock.letter import draft
from free_time_clock.report import json_report, markdown_report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    events = read_table(root / "examples/events.csv", EVENT_FIELDS)
    clean = check(
        read_table(root / "examples/invoices.csv", INVOICE_FIELDS), events, date(2026, 12, 6)
    )
    review = check(
        read_table(root / "examples/review-invoices.csv", INVOICE_FIELDS), events, date(2026, 12, 6)
    )
    outputs = {
        "check.md": markdown_report(clean),
        "check.json": json_report(clean),
        "review.md": markdown_report(review),
        "review.json": json_report(review),
        "review-letter.txt": draft(review, "SYNTHETIC-REVIEW-001", "correction"),
    }
    for name, content in outputs.items():
        path = root / "examples/reports" / name
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Report differs: {path}")
        else:
            path.write_text(content, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
