# free-time-clock

[![tests](https://github.com/philipp-gandolfi/free-time-clock/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/free-time-clock/actions/workflows/tests.yml)

**Every container has a clock. free-time-clock checks the dates and information behind a demurrage or detention invoice, line by line, and names the rule behind each finding.**

**For freight buyers: [the 25-invoice check](OFFER.md).** Send 25 demurrage and detention invoices, and within five U.S. business days of receiving the full set you get one answer for each: pay, dispute, or cannot say, with the rule behind every finding.

Independent open-source project. Not affiliated with or endorsed by the Federal Maritime Commission or any carrier, marine terminal operator or port.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard-library runtime · SYNTHETIC data only.
[Case study](case-study/) · [SYNTHETIC report](examples/reports/review.md) ·
[Browser calculator](https://philipp-gandolfi.github.io/free-time-clock/) ([source](docs/index.html)).

## Try it in five minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/free-time-clock?quickstart=1)

**No install:** open a codespace and wait until the terminal is ready (about two minutes).
A codespace runs on the free monthly hours of your own GitHub account. Then run:

```sh
free-time-clock check examples/invoices.csv examples/events.csv --as-of 2026-12-06
free-time-clock measure examples/invoices.csv examples/events.csv --as-of 2026-12-06
free-time-clock check examples/review-invoices.csv examples/events.csv --as-of 2026-12-06
```

The last command deliberately returns 1. Its SYNTHETIC input has evidence gaps.
With Python 3.11–3.13:

```sh
git clone https://github.com/philipp-gandolfi/free-time-clock
cd free-time-clock
python -m venv .venv
. .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -e .
free-time-clock check examples/invoices.csv examples/events.csv --as-of 2026-12-06
```

The calculator runs [online](https://philipp-gandolfi.github.io/free-time-clock/), or open `docs/index.html` directly to run it locally.

## What you will see

The SYNTHETIC clean file has one row for each of a direct import invoice, an NVOCC
onward invoice and an export detention invoice. Four free calendar dates run from
Nov. 1 through Nov. 4, 2026. With Nov. 6 included as the closing event date, the
modeled charge dates are Nov. 5 and Nov. 6. The supplied rates add to $250.
The direct invoice's verified issue date is Nov. 30, 24 calendar days after its
last charge date. All three rows have usable event endpoints. [FT-008]

Every finding names the file, physical starting line, field, severity and rule
section. Empty normalized fields require checking the original invoice and
attachments. A report supports a record review. [FT-009]

## Why this exists

The FMC's rule requires identifying, timing, rate, dispute and certification
information on or with D&D invoices. Sections 541.5 and 541.7 describe payment
consequences for missing minimum information and late issuance. This package
reports evidence requiring review under those sections. [FT-001] [FT-003]

The version checked Dec. 6, 2026 shows section 541.4 as reserved. The FMC explained
that the 2025 court decision set aside that section while the remaining
requirements continued. The tool retains the billed-party-basis field required
by section 541.6(a)(4). [FT-005]

## The data contract

[Invoice contract](contract/free-time-clock.contract.yaml) ·
[Invoice row schema](contract/free-time-clock.schema.json) ·
[Event row schema](contract/events.schema.json).

| File | One row per | Contents |
|---|---|---|
| Invoices | Invoice, container and fee type | Invoice-stated fields, separately verified issuance evidence, normalized dispute terms and supplied policy |
| Events | Movement, container and milestone | Terminal-local civil date, event kind and source reference |

All columns in the contract must appear, in any order. Optional values stay empty.
Dates use `YYYY-MM-DD`. Pipe-separated lists preserve each charged date.
`specific_rates` expands rate tiers to `date=amount` entries.
`invoice_total` repeats the full D&D invoice total across its rows.
Supply every D&D row of an invoice for the total reconciliation. Tax, freight,
credits and mixed non-D&D lines require a separate reconciliation.

The contract maps every invoice minimum to section 541.6. Additional fields
record evidence and user choices. They are implementation fields. [FT-001] [FT-009]

| Stretch | From → to | Basis and exclusions |
|---|---|---|
| `invoice_lag` | Last listed charge date → printed `invoice_date` | Elapsed calendar days, excluding start date. Missing or reversed endpoints unmeasured. |
| `issuance_clock` | Last charge date for VOCC/MTO, or upstream invoice issuance for NVOCC → own issuance | Elapsed calendar days. The NVOCC anchor uses upstream issuance. [FT-002] |
| `free_time` | First → last eligible free date under supplied policy | Inclusive eligible date count. Zero allowance prints zero. Missing policy or events withholds replay. |
| `chargeable_days` | Day after free dates, capped at closing event → closing event | Eligible dates under supplied day basis, closures and closing-day choice. |

Import demurrage uses availability → pickup. Import detention uses pickup → empty
return. Export demurrage uses full return → vessel load. Export detention uses
empty release → full return. These are selectable model conventions represented
by the contract. Confirm their use against the actual tariff or agreement. [FT-007]

Business days mean Monday–Friday minus supplied closed dates.
Closures affect both free and charge days in this model. The default is absent
until the user supplies policy choices. Repeated event keys are all withheld.
Scope-excluded invoice rows have no regulatory or measurement result.
Other rows retain their evidence spans, including rows with invoice errors.
Counts always describe individual invoice rows. [FT-009]

| Rule | Severity | What check reports | Rule section |
|---|---|---|---|
| `DD-001` | error | Invoice row cannot be identified or read | 46 CFR 541.2–541.3, 541.6 |
| `DD-002` | error | Invoice identifying information needs review | 46 CFR 541.6(a) |
| `DD-003` | error | Invoice timing information needs review | 46 CFR 541.6(b) |
| `DD-004` | error | Invoice rate information needs review | 46 CFR 541.6(c) |
| `DD-005` | error | Invoice dispute information needs review | 46 CFR 541.6(d) |
| `DD-006` | error | Invoice certification needs review | 46 CFR 541.6(e) |
| `DD-007` | error | Invoice rows repeat or disagree | 46 CFR 541.6(a)–(c) |
| `DD-008` | error | Recorded dates are out of order | 46 CFR 541.6(b), 541.7–541.8 |
| `DD-009` | error | Direct issuance exceeds 30 calendar days | 46 CFR 541.7(a) |
| `DD-010` | error | NVOCC issuance exceeds 30 calendar days | 46 CFR 541.7(b) |
| `DD-011` | error | Corrected issuance exceeds 30 calendar days | 46 CFR 541.7(d) |
| `DD-012` | warning | Issuance clock lacks a verified input | 46 CFR 541.7(a), (b), (d) |
| `DD-013` | error | Request window is shorter than 30 calendar days | 46 CFR 541.6(d)(3), 541.8(a) |
| `DD-014` | warning | Response timing needs review | 46 CFR 541.6(d)(3), 541.8(b) |
| `DD-015` | info | Dispute timing lacks a measurable input | 46 CFR 541.7(c), 541.8 |
| `DD-016` | error | NVOCC notice window is shorter than 30 calendar days | 46 CFR 541.7(c) |
| `DD-017` | error | Event row is invalid or ambiguous | 46 CFR 541.6(b)(4)–(8) |
| `DD-018` | info | Event clock lacks a usable endpoint | 46 CFR 541.6(b)(4)–(8) |
| `DD-019` | warning | Free time differs from the supplied policy model | 46 CFR 541.6(b)(3)–(5) |
| `DD-020` | warning | Billed dates differ from the supplied policy model | 46 CFR 541.6(b)(8) |
| `DD-021` | warning | Invoice date differs from the supporting event | 46 CFR 541.6(b)(6)–(7) |
| `DD-022` | warning | Part 541 scope is excluded or unconfirmed | 46 CFR 541.2–541.3 |
| `DD-023` | info | Policy model inputs are missing or unsupported | 46 CFR 541.6(b)(3)–(5), (8), (c)(2) |
| `DD-024` | error | Invoice total differs from date-specific rates | 46 CFR 541.6(c)(1), (3) |

## Commands

| Command | Result |
|---|---|
| `free-time-clock check INVOICES EVENTS` | Markdown findings, evidence spans and modeled dates |
| `free-time-clock measure INVOICES EVENTS` | The same full evidence report, including findings that affect interpretation |
| `free-time-clock letter INVOICES EVENTS --invoice ID --remedy correction` | Unsent record-review inquiry. Remedies also include `waiver` and `refund`. |
| `--as-of YYYY-MM-DD` | Observation date used to flag a request lacking a recorded timely response attempt |
| `--output PATH` | Write the report or inquiry locally |
| `--json` | Structured findings and measurement coverage for check or measure |

Exit codes are 0 without errors, 1 with error findings, and 2 for unreadable
inputs, invalid commands or write errors. Findings and inquiry text still print
when the exit code is 1. Input paths are protected from output overwriting.

```sh
free-time-clock letter examples/review-invoices.csv examples/events.csv \
  --invoice SYNTHETIC-REVIEW-001 --remedy correction --as-of 2026-12-06
python scripts/build_reports.py --check
```

[CargoWise/cw1kit mapping example](examples/cw1kit-mapping/) provides a proposed
milestone sidecar. cw1kit's process event contract carries references to evidence.
A local adapter supplies the operational milestones required for free time. [FT-010]

## Honest limits

- All distributed invoices, events, policies and calculations are SYNTHETIC.
  Production invoice accuracy, savings and reimbursement outcomes are unmeasured.
- Regulatory text was checked Dec. 6, 2026. The eCFR displayed Title 46 current
  through Dec. 3. Future amendments require a new review. [FT-011]
- Scope follows section 541.2. Billing relationships among and between ocean
  common carriers and MTOs are excluded. The implementation withholds invoices
  dated before May 28, 2024 and records with unconfirmed scope. [FT-004] [FT-009]
- Dispute URLs, contact reachability, the legal sufficiency of certification text,
  tariff applicability and actual issuance evidence require human verification.
  The sample .invalid URL is a SYNTHETIC extraction example.
- Section 541.8(b) requires an attempt to resolve a request within the applicable
  period. A missing recorded attempt produces a review warning. The agreement
  field requires evidence of both parties' agreement. [FT-006]
- Interpretation of the supplied record and policy is identified throughout.
  Not legal advice. Keep the original documents and obtain qualified advice
  when deciding liability, payment or procedural rights.

## License and citation

Apache 2.0. See [LICENSE](LICENSE), [NOTICE](NOTICE) and [CITATION.cff](CITATION.cff).
[Claims ledger](case-study/claims-ledger.md) records evidence and allowed wording.
Use `pytest`, Hypothesis, Ruff 0.16.9, mypy 2.4.1 strict and the browser reference
tests to review a change. The workflow covers Python 3.11, 3.12 and 3.13.

Philipp Gandolfi · philipp.gandolfi@gmail.com
