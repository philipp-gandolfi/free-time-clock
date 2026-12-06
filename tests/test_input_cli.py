"""SYNTHETIC strict CSV and public command entry point regression cases."""

import json
from pathlib import Path

import pytest

from free_time_clock.cli import main
from free_time_clock.contract import INVOICE_FIELDS, InputError, read_table

ROOT = Path(__file__).resolve().parents[1]


def test_cli_exit_codes(tmp_path, capsys):
    invoices, events = ROOT / "examples/invoices.csv", ROOT / "examples/events.csv"
    assert main(["check", str(invoices), str(events), "--as-of", "2026-12-06", "--json"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["data_status"] == "SYNTHETIC"
    assert main(["check", str(ROOT / "examples/review-invoices.csv"), str(events)]) == 1
    assert main(["check", str(tmp_path / "absent.csv"), str(events)]) == 2
    assert main(["check", str(invoices), str(events), "--as-of", "invalid"]) == 2
    assert main(["check", str(invoices), str(events), "--output", str(invoices)]) == 2


def test_letter_entry_point(tmp_path):
    output = tmp_path / "letter.txt"
    assert (
        main(
            [
                "letter",
                str(ROOT / "examples/review-invoices.csv"),
                str(ROOT / "examples/events.csv"),
                "--invoice",
                "SYNTHETIC-REVIEW-001",
                "--remedy",
                "refund",
                "--output",
                str(output),
            ]
        )
        == 1
    )
    text = output.read_text()
    assert "Not legal advice" in text and "refund" in text and "46 CFR 541.7(a)" in text
    assert (
        main(
            [
                "letter",
                str(ROOT / "examples/invoices.csv"),
                str(ROOT / "examples/events.csv"),
                "--invoice",
                "absent",
            ]
        )
        == 2
    )


def test_strict_csv_line(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("# SYNTHETIC\n" + ",".join(INVOICE_FIELDS) + '\n"never closed\nnext')
    with pytest.raises(InputError, match="bad.csv:3: unreadable CSV"):
        read_table(path, INVOICE_FIELDS)


@pytest.mark.parametrize("content", ["x,x\n1,2\n", "x\n1\n", ""])
def test_bad_header(tmp_path, content):
    path = tmp_path / "bad.csv"
    path.write_text(content)
    with pytest.raises(InputError, match="invalid header"):
        read_table(path, INVOICE_FIELDS)


def test_multiline_record_keeps_start_line(tmp_path):
    import csv

    path = tmp_path / "multiline.csv"
    with path.open("w", newline="") as stream:
        stream.write("# SYNTHETIC\n")
        writer = csv.writer(stream)
        writer.writerow(INVOICE_FIELDS)
        row = {key: "" for key in INVOICE_FIELDS}
        row["invoice_id"] = "SYNTHETIC\nmultiline"
        writer.writerow([row[key] for key in INVOICE_FIELDS])
        writer.writerow([row[key] for key in INVOICE_FIELDS])
    table = read_table(path, INVOICE_FIELDS)
    assert [row.line for row in table.rows] == [3, 5]
