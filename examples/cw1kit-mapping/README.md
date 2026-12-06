# SYNTHETIC CargoWise export mapping proposal

This worked mapping joins a proposed operational milestone export to cw1kit
evidence references. Field labels and milestone codes in the source CSV are
illustrative adapter outputs. A production export needs its owner's field map
and terminal timezone.

| Illustrative adapter field | Target field | Treatment |
|---|---|---|
| movement_key | movement_id | Explicit local movement key |
| box_key | container_id | Preserve the synthetic identifier |
| milestone_key | event | Map only the declared illustrative codes |
| occurred_at | event_date | UTC timestamp converted to supplied terminal timezone, then civil date |
| evidence_reference | source_ref | Same reference as the cw1kit step.evidence event |
| data_status | data_status | Must be SYNTHETIC in this example |

The input sidecar declares a timezone on every row. On Nov. 1, 2026 at
07:00 UTC, the America/Los_Angeles civil date is Nov. 1. The resulting available
and pickup dates match the first movement of examples/events.csv.

From the repository root:

```sh
python examples/cw1kit-mapping/map_events.py \
  examples/cw1kit-mapping/SYNTHETIC-export.csv mapped-events.csv
free-time-clock check examples/invoices.csv mapped-events.csv
```

The mapped file supplies the first movement only. The other example movements
therefore have unmeasured event clocks. The main invoice checks still run.

The adjacent SYNTHETIC-cw1kit-events.jsonl uses cw1kit's step.evidence envelope
and the same references. Its process step is status. The operational milestone
meaning stays in the explicitly mapped sidecar. Do not infer availability from
a generic step completion. Invoice amounts and parties stay in the separately
authorized invoice input. CargoWise is a trademark of WiseTech Global.

[cw1kit contract](https://github.com/philipp-gandolfi/cw1kit/tree/main/contract)
