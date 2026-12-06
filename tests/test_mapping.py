"""SYNTHETIC mapping through its normal script entry point."""

import os
import subprocess
import sys
from pathlib import Path

from free_time_clock.contract import EVENT_FIELDS, read_table

ROOT = Path(__file__).resolve().parents[1]


def test_mapping_script(tmp_path):
    output = tmp_path / "mapped.csv"
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "examples/cw1kit-mapping/map_events.py"),
            str(ROOT / "examples/cw1kit-mapping/SYNTHETIC-export.csv"),
            str(output),
        ],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    actual = read_table(output, EVENT_FIELDS)
    expected = read_table(
        ROOT / "examples/cw1kit-mapping/SYNTHETIC-mapped-events.csv", EVENT_FIELDS
    )
    assert actual.rows == expected.rows
    assert actual.synthetic
