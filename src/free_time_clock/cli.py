"""The public command-line entry point."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .check import check
from .contract import EVENT_FIELDS, INVOICE_FIELDS, InputError, iso_date, read_table
from .letter import draft
from .report import json_report, markdown_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="free-time-clock")
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("check", "measure", "letter"):
        item = sub.add_parser(command)
        item.add_argument("invoices", type=Path)
        item.add_argument("events", type=Path)
        item.add_argument("--as-of", default=date.today().isoformat())
        item.add_argument("--output", type=Path)
        if command != "letter":
            item.add_argument("--json", action="store_true")
        else:
            item.add_argument("--invoice", required=True)
            item.add_argument(
                "--remedy", choices=("correction", "waiver", "refund"), default="correction"
            )
    args = parser.parse_args(argv)
    try:
        as_of = iso_date(args.as_of)
        if as_of is None:
            raise InputError("--as-of needs a real YYYY-MM-DD date")
        if args.invoices.resolve() == args.events.resolve():
            raise InputError("Invoices and events must be distinct files")
        if args.output and args.output.resolve() in {
            args.invoices.resolve(),
            args.events.resolve(),
        }:
            raise InputError("Output must be distinct from the input files")
        result = check(
            read_table(args.invoices, INVOICE_FIELDS), read_table(args.events, EVENT_FIELDS), as_of
        )
        if args.command == "letter":
            output = draft(result, args.invoice, args.remedy)
        else:
            output = json_report(result) if args.json else markdown_report(result)
        if args.output:
            args.output.write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
        return int(result.has_errors)
    except (InputError, ValueError, OSError) as exc:
        print(f"free-time-clock: {exc}", file=sys.stderr)
        return 2
