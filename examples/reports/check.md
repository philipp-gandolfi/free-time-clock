# free-time-clock findings

SYNTHETIC

As of 2026-12-06. 3 invoice rows, 7 event rows. 0 errors, 0 warnings, 3 information findings.

Interpretation of normalized evidence. Verify the original invoice, attachments, policy and issue-date evidence. Empty extracted fields can reflect extraction gaps. Certification presence is checked; truth and liability require human review. Not legal advice. No determination of an amount payable.

Rule text checked December 6, 2026. [46 CFR Part 541](https://www.ecfr.gov/current/title-46/chapter-IV/subchapter-B/part-541).

## Findings

| File | Line | Rule | Severity | Field | Finding | Rule section |
|---|---:|---|---|---|---|---|
| invoices.csv | 3 | `DD-015` | info | `request_received_on` | Dispute timing lacks a measurable input. No request receipt recorded; response attempt interval is unmeasured. | 46 CFR 541.7(c), 541.8 |
| invoices.csv | 4 | `DD-015` | info | `request_received_on` | Dispute timing lacks a measurable input. No request receipt recorded; response attempt interval is unmeasured. | 46 CFR 541.7(c), 541.8 |
| invoices.csv | 5 | `DD-015` | info | `request_received_on` | Dispute timing lacks a measurable input. No request receipt recorded; response attempt interval is unmeasured. | 46 CFR 541.7(c), 541.8 |

## Measured stretches

Calendar lags exclude the start date and include the end date. Policy counts list eligible dates inclusively with explicit closing-day and closure settings. Weekdays mean Monday through Friday. Each count describes this row only. Missing or reversed endpoints remain unmeasured. Scope-excluded rows are omitted. Rows with invoice errors retain their evidence spans for review. Event errors exclude the affected milestone from replay.

| Invoice line | Stretch | From field | From date | To field | To date | Days | Basis | Exclusion |
|---:|---|---|---|---|---|---:|---|---|
| 3 | invoice_lag | last charged date | 2026-11-06 | invoice_date | 2026-11-30 | 24 | calendar | none |
| 3 | issuance_clock | last charged date | 2026-11-06 | issued_on | 2026-11-30 | 24 | calendar | none |
| 3 | free_time | first eligible free date or counting start | 2026-11-01 | last eligible free date or counting start | 2026-11-04 | 4 | calendar | none |
| 3 | chargeable_days | counting_start after free time, capped at end event | 2026-11-05 | closing event | 2026-11-06 | 2 | calendar | none |
| 4 | invoice_lag | last charged date | 2026-11-06 | invoice_date | 2026-12-01 | 25 | calendar | none |
| 4 | issuance_clock | upstream_issued_on | 2026-11-06 | issued_on | 2026-12-01 | 25 | calendar | none |
| 4 | free_time | first eligible free date or counting start | 2026-11-01 | last eligible free date or counting start | 2026-11-04 | 4 | calendar | none |
| 4 | chargeable_days | counting_start after free time, capped at end event | 2026-11-05 | closing event | 2026-11-06 | 2 | calendar | none |
| 5 | invoice_lag | last charged date | 2026-11-06 | invoice_date | 2026-11-30 | 24 | calendar | none |
| 5 | issuance_clock | last charged date | 2026-11-06 | issued_on | 2026-11-30 | 24 | calendar | none |
| 5 | free_time | first eligible free date or counting start | 2026-11-01 | last eligible free date or counting start | 2026-11-04 | 4 | calendar | none |
| 5 | chargeable_days | counting_start after free time, capped at end event | 2026-11-05 | closing event | 2026-11-06 | 2 | calendar | none |

## Policy replay

Invoice line 3. Opening event 2026-11-01, closing event 2026-11-06, counting start 2026-11-01. Closing day included True.

Free dates 2026-11-01, 2026-11-02, 2026-11-03, 2026-11-04. Modeled charge dates 2026-11-05, 2026-11-06.

Invoice line 4. Opening event 2026-11-01, closing event 2026-11-06, counting start 2026-11-01. Closing day included True.

Free dates 2026-11-01, 2026-11-02, 2026-11-03, 2026-11-04. Modeled charge dates 2026-11-05, 2026-11-06.

Invoice line 5. Opening event 2026-11-01, closing event 2026-11-06, counting start 2026-11-01. Closing day included True.

Free dates 2026-11-01, 2026-11-02, 2026-11-03, 2026-11-04. Modeled charge dates 2026-11-05, 2026-11-06.

