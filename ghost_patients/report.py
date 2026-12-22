"""Turn the findings for one table into a verdict and a page of plain text."""

from __future__ import annotations

import pandas as pd

from .checks import (MIN_ROWS, Finding, blended_rows, endless_decimals, even_groups, flat_measurements,
                     linked_pairs, prepare, repeated_rows)

# Cut-offs were set by hand while looking at the real tables in benchmark/, so the
# false-alarm rate there is a little kinder than it would be on new data.
FEW_LINKS = 0.05
HALF = 0.5
MANY_COPIES = 0.30
BLENDED = 0.05
# Equal groups, long decimals and copied rows turn up in plenty of honest tables
# (designed experiments, averages, surveys), so on their own they are only notes.
STRONG = {"Nothing is related", "Flat measurements"}


def inspect(table: pd.DataFrame) -> list[Finding]:
    """Run every check. A finding with flagged=True is a sign the table was generated."""
    measured, groups = prepare(table)
    n_m, n_g = measured.shape[1], groups.shape[1]
    out = []
    share, pairs = linked_pairs(measured, groups)
    if pairs >= 6:
        out.append(Finding("Nothing is related", share, pairs, share < FEW_LINKS,
                           f"{share:.0%} of {pairs} column pairs are related. In real tables of people, age, "
                           "weight, blood pressure and illness move together."))
    flat = flat_measurements(measured)
    if n_m >= 3:
        out.append(Finding("Flat measurements", len(flat) / n_m, n_m, len(flat) >= 3 and len(flat) / n_m >= HALF,
                           f"{len(flat)} of {n_m} measurements are spread evenly from lowest to highest. "
                           "Bodies bunch around a middle value.", flat))
    even = even_groups(groups)
    if n_g >= 3:
        out.append(Finding("Equal groups", len(even) / n_g, n_g, len(even) >= 3 and len(even) / n_g >= HALF,
                           f"{len(even)} of {n_g} categories have the same number of people in every group.", even))
    long = endless_decimals(measured)
    if n_m >= 3:
        out.append(Finding("Endless decimals", len(long) / n_m, n_m, len(long) >= 3 and len(long) / n_m >= HALF,
                           f"{len(long)} of {n_m} measurements carry six or more decimals.", long))
    copies = repeated_rows(table)
    out.append(Finding("Copied rows", copies, len(table), copies >= MANY_COPIES,
                       f"{copies:.0%} of rows repeat an earlier row once ID columns are ignored."))
    mixed, used, example = blended_rows(table)
    if used >= 4 and mixed == mixed:
        text = f"{mixed:.0%} of the rows tested sit exactly between two other rows."
        if example:
            row, one, two, part = example
            text += f" Row {row:,} is {part:.0%} of the way from row {one:,} to row {two:,} in every number."
        out.append(Finding("Blended rows", mixed, used, mixed >= BLENDED, text))
    return out


def verdict(findings: list[Finding], rows: int) -> str:
    if rows < MIN_ROWS:
        return "Too few rows to tell"
    signs = {f.check for f in findings if f.flagged}
    if "Nothing is related" in signs and len(signs) >= 2:
        return "Looks generated"
    if "Blended rows" in signs:
        return "Padded with invented rows"
    if signs & STRONG:
        return "Look closer"
    if not any(f.check == "Nothing is related" for f in findings):
        return "Not enough columns to tell"
    return "No sign found"


def text_report(name: str, table: pd.DataFrame) -> str:
    findings = inspect(table)
    lines = [f"{name}: {len(table):,} rows, {table.shape[1]} columns", f"Verdict: {verdict(findings, len(table))}", ""]
    for f in findings:
        lines.append(f"  [{'x' if f.flagged else ' '}] {f.check}: {f.text}")
        if f.flagged and f.columns:
            lines.append("      " + ", ".join(f.columns[:12]) + (" ..." if len(f.columns) > 12 else ""))
    lines += ["", "\"No sign found\" does not mean the data is real. Ask where, when and by whom it was collected."]
    return "\n".join(lines)
