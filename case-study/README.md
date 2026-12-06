# Every container has a clock

Independent open-source project. Not affiliated with or endorsed by the Federal Maritime Commission or any carrier, marine terminal operator or port.

A demurrage or detention invoice needs dates that a customer can follow. The
Federal Maritime Commission's billing rule calls for the free-time allowance,
its start and end, and the specific dates charged. It also calls for the rate
and the information needed to ask for a review. Each field gives an operations
team a part of the record it needs to examine a charge. [FT-001]

The amount involved can be substantial. In its 2024 final rule, the FMC said
nine major carriers serving U.S. liner trades had assessed about $8.9 billion
in demurrage and detention charges over a two-year period between 2020 and
2022, collecting about $6.9 billion. Those totals describe the group and period
in the rule's introduction. They provide context for the recordkeeping question
that free-time-clock addresses. [FT-012]

## Two issuance clocks

For a direct billing party, section 541.7(a) sets a 30-calendar-day period from
the date the charge was last incurred to issuance of the invoice. An NVOCC has
a different anchor. Its 30-day period runs from the issuance date of the
upstream invoice it received. Keeping upstream issuance and upstream receipt
in separate fields prevents the later receipt from silently moving that
clock. Correcting the recipient also has a last-charge-date condition under
section 541.7(d). [FT-002]

The rule connects invoice information and issuance timing to payment obligations.
Section 541.5 addresses an invoice missing required minimum information.
Section 541.7 addresses issuance outside the prescribed periods. Applying those
provisions to a particular charge requires the original invoice, its
attachments, evidence of issuance and the facts of the billing relationship.
A blank extraction cell is a reason to inspect those records. [FT-003] [FT-009]

The governing text also changed after the initial rule. The FMC reported that
a September 2025 court decision set aside section 541.4, concerning who could
receive an invoice, while the remaining requirements continued. The current
eCFR shows that section as reserved. Section 541.6(a)(4) still calls for the
basis for treating the billed party as liable. The package preserves that
field and applies the current text checked Dec. 6, 2026. [FT-005] [FT-011]

## Count the dates behind the bill

Free time depends on the applicable terms and the events that start and close
a period. This package asks the operator to supply that policy explicitly.
For an import demurrage illustration, it models availability to pickup. For
import detention, it models pickup to empty return. Export models use full
return to vessel load, or empty release to full return. The operator records
which event day counts, whether the closing day counts, and any excluded
dates. These choices are documented implementation interpretations. [FT-007]

In the SYNTHETIC example, availability is Nov. 1, 2026 and pickup is Nov. 6.
The supplied model allows four calendar days beginning on the availability
date, with the pickup date included. Nov. 1 through Nov. 4 are free dates.
Nov. 5 and Nov. 6 are modeled charge dates. Their supplied rates, $100 and
$150, add to the $250 invoice total. The Nov. 30 issue date is 24 elapsed
calendar days after the last charge date. All three clean example rows have
the event endpoints their models require. [FT-008]

Those calculations come from fictional records. The package makes each date
and counting choice visible so a reviewer can change the policy and examine
the result. Duplicate milestone records are withheld until someone selects
the evidence. Missing endpoints leave a measurement open. Invoice errors
remain visible alongside their evidence spans. [FT-009]

## A useful first review

The tool produces a file-and-line finding with a rule section, then can draft
an inquiry requesting correction, waiver or refund. It checks that the
normalized record contains dispute information and certifications. A person
checks their substance and the original documents. The draft states that it
is not legal advice and asks the billing team for supporting records. [FT-009]

The dispute clock deserves its own evidence. Section 541.8 allows at least
30 calendar days from invoice issuance to request mitigation, refund or
waiver. After receiving a request, the billing party must attempt resolution
within 30 calendar days, or at a later mutually agreed date. Recording an
attempt and an agreement separately preserves that distinction. [FT-006]

The project invites brokers, forwarders, truckers and importers to try the
SYNTHETIC example and identify a field or boundary that needs correction.
It includes a local browser calculator and a mapping proposal alongside
cw1kit, whose process-event contract uses evidence references. Apache 2.0
allows teams to inspect and adapt the implementation. Real invoice outcomes
and operational savings remain unmeasured. [FT-009] [FT-010] [FT-013]
