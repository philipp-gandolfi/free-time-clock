"""Draft an unsent inquiry from the findings for one invoice."""

from __future__ import annotations

from .check import Result
from .contract import RULES


def draft(result: Result, invoice_id: str, remedy: str) -> str:
    rows = [row for row in result.invoices.rows if row["invoice_id"] == invoice_id]
    if not rows:
        raise ValueError("Invoice ID is absent from this file")
    selected = {row.line for row in rows}
    findings = [
        item
        for item in result.findings
        if item.file == result.invoices.name and item.line in selected
    ]
    status = "SYNTHETIC" if result.invoices.synthetic or result.events.synthetic else "PRIVATE"
    lines = [
        f"{status} — UNSENT DRAFT",
        "",
        "Not legal advice.",
        "",
        f"Subject: Request for review of invoice {invoice_id}",
        "",
        "To the billing review team,",
        "",
        f"Please review the recorded information for this invoice and consider {remedy} "
        "where your review supports it. The attached check of normalized records found:",
        "",
    ]
    for item in findings:
        lines.append(
            f"- Line {item.line}, {item.field}. {RULES[item.rule].title}. "
            f"{item.detail} Reference 46 CFR {item.section}."
        )
    if not findings:
        lines.append(
            "- No invoice finding in the supplied inputs. Please confirm the supporting records."
        )
    lines += [
        "",
        "The event file should also be reviewed for missing or ambiguous milestones. "
        "Please confirm the original invoice contents, issue-date evidence, applicable tariff "
        "or agreement, and the process and deadline for this request. These observations are "
        "offered for review of the record. Please explain any difference and provide the "
        "supporting dates and rate calculation.",
        "",
        "Thank you.",
        "",
    ]
    return "\n".join(lines)
