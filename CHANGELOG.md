# Changelog

## Unreleased

- `OFFER.md`: the 25-invoice check, a hand review of 25 demurrage and detention invoices with one answer for each (pay, dispute or cannot say) and the rule behind every finding. One sentence at the top of the README links to it.

## 0.1.0

First version.

- Line-numbered invoice checks `DD-001` to `DD-024` against the information and timing requirements of 46 CFR part 541, with a data contract in YAML and JSON Schemas for invoice and event rows.
- Event replay for free time and chargeable days under a supplied policy, and an unsent record-review inquiry (`letter`).
- SYNTHETIC import, export, NVOCC and boundary examples, a CargoWise/cw1kit mapping example and a local browser calculator with the same reference values as the Python package.
