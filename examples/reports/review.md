# free-time-clock findings

SYNTHETIC

As of 2026-12-06. 1 invoice rows, 7 event rows. 7 errors, 2 warnings, 1 information findings.

Interpretation of normalized evidence. Verify the original invoice, attachments, policy and issue-date evidence. Empty extracted fields can reflect extraction gaps. Certification presence is checked; truth and liability require human review. Not legal advice. No determination of an amount payable.

Rule text checked December 6, 2026. [46 CFR Part 541](https://www.ecfr.gov/current/title-46/chapter-IV/subchapter-B/part-541).

## Findings

| File | Line | Rule | Severity | Field | Finding | Rule section |
|---|---:|---|---|---|---|---|
| review-invoices.csv | 3 | `DD-002` | error | `billed_party_basis` | Invoice identifying information needs review. Normalized invoice field is empty; verify the original invoice and attachments. | 46 CFR 541.6(a)(4) |
| review-invoices.csv | 3 | `DD-005` | error | `dispute_instructions` | Invoice dispute information needs review. Normalized invoice field is empty; verify the original invoice and attachments. | 46 CFR 541.6(d)(2) |
| review-invoices.csv | 3 | `DD-006` | error | `cert_fmc_rules` | Invoice certification needs review. Normalized invoice field is empty; verify the original invoice and attachments. | 46 CFR 541.6(e)(1) |
| review-invoices.csv | 3 | `DD-009` | error | `issued_on` | Direct issuance exceeds 30 calendar days. Recorded issuance interval is 31 calendar days; threshold is 30. | 46 CFR 541.7(a) |
| review-invoices.csv | 3 | `DD-013` | error | `request_days_from_issue` | Request window is shorter than 30 calendar days. Normalized request terms allow fewer than 30 calendar days. | 46 CFR 541.6(d)(3), 541.8(a) |
| review-invoices.csv | 3 | `DD-013` | error | `request_deadline` | Request window is shorter than 30 calendar days. Recorded request deadline is fewer than 30 calendar days after issuance. | 46 CFR 541.6(d)(3), 541.8(a) |
| review-invoices.csv | 3 | `DD-015` | info | `request_received_on` | Dispute timing lacks a measurable input. No request receipt recorded; response attempt interval is unmeasured. | 46 CFR 541.7(c), 541.8 |
| review-invoices.csv | 3 | `DD-019` | warning | `free_time` | Free time differs from the supplied policy model. Invoice free-time fields differ from event replay under the supplied policy. | 46 CFR 541.6(b)(3)–(5) |
| review-invoices.csv | 3 | `DD-020` | warning | `charged_dates` | Billed dates differ from the supplied policy model. Billed dates and modeled eligible dates differ. Review closures, exemptions and policy. | 46 CFR 541.6(b)(8) |
| review-invoices.csv | 3 | `DD-024` | error | `invoice_total` | Invoice total differs from date-specific rates. Invoice total differs from the sum of date-specific rates across its rows. | 46 CFR 541.6(c)(1), (3) |

## Measured stretches

Calendar lags exclude the start date and include the end date. Policy counts list eligible dates inclusively with explicit closing-day and closure settings. Weekdays mean Monday through Friday. Each count describes this row only. Missing or reversed endpoints remain unmeasured. Scope-excluded rows are omitted. Rows with invoice errors retain their evidence spans for review. Event errors exclude the affected milestone from replay.

| Invoice line | Stretch | From field | From date | To field | To date | Days | Basis | Exclusion |
|---:|---|---|---|---|---|---:|---|---|
| 3 | invoice_lag | last charged date | 2026-11-05 | invoice_date | 2026-12-06 | 31 | calendar | none |
| 3 | issuance_clock | last charged date | 2026-11-05 | issued_on | 2026-12-06 | 31 | calendar | none |
| 3 | free_time | first eligible free date or counting start | 2026-11-01 | last eligible free date or counting start | 2026-11-04 | 4 | calendar | none |
| 3 | chargeable_days | counting_start after free time, capped at end event | 2026-11-05 | closing event | 2026-11-06 | 2 | calendar | none |

## Policy replay

Invoice line 3. Opening event 2026-11-01, closing event 2026-11-06, counting start 2026-11-01. Closing day included True.

Free dates 2026-11-01, 2026-11-02, 2026-11-03, 2026-11-04. Modeled charge dates 2026-11-05, 2026-11-06.

