"""Translate the explicitly defined SYNTHETIC milestone adapter CSV."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from free_time_clock.contract import EVENT_FIELDS, InputError, read_table

SOURCE_FIELDS = (
    "movement_key",
    "box_key",
    "milestone_key",
    "occurred_at",
    "terminal_timezone",
    "evidence_reference",
    "data_status",
)
MILESTONES = {"MODEL_AVAILABLE": "available", "MODEL_PICKUP": "pickup"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Output must be distinct from source")
    source = read_table(args.source, SOURCE_FIELDS)
    rows = []
    for row in source.rows:
        if row["data_status"] != "SYNTHETIC":
            raise InputError("This example adapter accepts SYNTHETIC records only")
        if not row["occurred_at"].endswith("Z"):
            raise InputError(f"Line {row.line}: expected explicit UTC timestamp")
        moment = datetime.fromisoformat(row["occurred_at"].replace("Z", "+00:00"))
        local = moment.astimezone(ZoneInfo(row["terminal_timezone"]))
        if row["milestone_key"] not in MILESTONES:
            raise InputError(f"Line {row.line}: unknown illustrative milestone")
        rows.append(
            {
                "movement_id": row["movement_key"],
                "container_id": row["box_key"],
                "event": MILESTONES[row["milestone_key"]],
                "event_date": local.date().isoformat(),
                "source_ref": row["evidence_reference"],
                "data_status": "SYNTHETIC",
            }
        )
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        stream.write("# SYNTHETIC\n")
        writer = csv.DictWriter(stream, fieldnames=EVENT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
