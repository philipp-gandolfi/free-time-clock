"""Stable Markdown and JSON output with scope and measurement coverage."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict

from .check import Result
from .contract import CFR, RULES

LIMITS = (
    "Interpretation of normalized evidence. Verify the original invoice, attachments, "
    "policy and issue-date evidence. Empty extracted fields can reflect extraction gaps. "
    "Certification presence is checked; truth and liability require human review. "
    "Not legal advice. No determination of an amount payable."
)


def safe(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").replace("\r", " ").replace("<", "&lt;")


def json_report(result: Result) -> str:
    content = {
        "data_status": "SYNTHETIC"
        if result.invoices.synthetic or result.events.synthetic
        else "PRIVATE",
        "as_of": result.as_of,
        "limits": LIMITS,
        "regulation": CFR,
        "invoice_rows": len(result.invoices.rows),
        "event_rows": len(result.events.rows),
        "findings": [
            {**asdict(item), "severity": item.severity, "title": RULES[item.rule].title}
            for item in result.findings
        ],
        "measurements": {
            str(key): [asdict(span) for span in value] for key, value in result.spans.items()
        },
        "modeled_dates": {str(key): asdict(window) for key, window in result.windows.items()},
    }
    return json.dumps(content, default=str, indent=2) + "\n"


def markdown_report(result: Result) -> str:
    status = "SYNTHETIC" if result.invoices.synthetic or result.events.synthetic else "PRIVATE"
    counts = Counter(item.severity for item in result.findings)
    lines = [
        "# free-time-clock findings",
        "",
        status,
        "",
        f"As of {result.as_of.isoformat()}. {len(result.invoices.rows)} invoice rows, "
        f"{len(result.events.rows)} event rows. {counts['error']} errors, "
        f"{counts['warning']} warnings, {counts['info']} information findings.",
        "",
        LIMITS,
        "",
        f"Rule text checked December 6, 2026. [46 CFR Part 541]({CFR}).",
        "",
        "## Findings",
        "",
        "| File | Line | Rule | Severity | Field | Finding | Rule section |",
        "|---|---:|---|---|---|---|---|",
    ]
    for item in result.findings:
        lines.append(
            f"| {safe(item.file)} | {item.line} | `{item.rule}` | {item.severity} | "
            f"`{item.field}` | {safe(RULES[item.rule].title)}. {safe(item.detail)} | "
            f"46 CFR {item.section} |"
        )
    if not result.findings:
        lines.append("| — | — | — | — | — | No findings in recorded inputs | — |")
    lines += [
        "",
        "## Measured stretches",
        "",
        "Calendar lags exclude the start date and include the end date. Policy counts list "
        "eligible dates inclusively with explicit closing-day and closure settings. "
        "Weekdays mean Monday through Friday. Each count describes this row only. "
        "Missing or reversed endpoints remain unmeasured. Scope-excluded rows are omitted. "
        "Rows with invoice errors retain their evidence spans for review. "
        "Event errors exclude the affected milestone from replay.",
        "",
        "| Invoice line | Stretch | From field | From date | To field | To date | "
        "Days | Basis | Exclusion |",
        "|---:|---|---|---|---|---|---:|---|---|",
    ]
    for line, spans in result.spans.items():
        for span in spans:
            lines.append(
                f"| {line} | {span.name} | {span.start_field} | {span.start or '—'} | "
                f"{span.end_field} | {span.end or '—'} | "
                f"{span.days if span.days is not None else '—'} | "
                f"{span.basis} | {span.exclusion or 'none'} |"
            )
    lines += ["", "## Policy replay", ""]
    for line, window in result.windows.items():
        free = ", ".join(map(str, window.free_dates)) or "none"
        charged = ", ".join(map(str, window.candidate_dates)) or "none"
        lines += [
            f"Invoice line {line}. Opening event {window.start_event}, "
            f"closing event {window.end_event}, counting start {window.counting_start}. "
            f"Closing day included {window.end_included}.",
            "",
            f"Free dates {free}. Modeled charge dates {charged}.",
            "",
        ]
    return "\n".join(lines) + "\n"
