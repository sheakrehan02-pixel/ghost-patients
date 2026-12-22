"""Signs that a table of people was generated, not measured.

Every check reads one table on its own. None needs a codebook or a trusted copy
to compare with. Each returns a share between 0 and 1 and a sentence that says
what was seen, so a reader can go and look at the columns named.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import stats

MAX_ROWS = 2000      # tests see at most this many rows, so a huge file is not judged more harshly
MAX_COLUMNS = 25
MIN_ROWS = 300       # below this the tests cannot tell chance from pattern


@dataclass
class Finding:
    check: str
    share: float                       # how much of the table shows the sign
    counted: int                       # how many columns or pairs were looked at
    flagged: bool
    text: str
    columns: list[str] = field(default_factory=list)


def prepare(table: pd.DataFrame, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a table into measured columns and category columns; drop IDs, dates, names and constants."""
    if len(table) > MAX_ROWS:
        table = table.sample(MAX_ROWS, random_state=seed)
    measured, groups = {}, {}
    for name in table.columns:
        col = table[name].replace([np.inf, -np.inf], np.nan)
        filled = col.dropna()
        distinct = filled.nunique()
        if len(filled) < 0.5 * len(table) or distinct < 2:
            continue
        number = pd.to_numeric(filled, errors="coerce") if filled.dtype != bool else None
        if number is not None and number.notna().mean() > 0.99:
            if distinct <= 12:
                groups[str(name)] = col
                continue
            whole = np.allclose(number.dropna() % 1, 0)
            if whole and distinct > 0.95 * len(filled):
                continue                                             # a row number or a patient ID
            measured[str(name)] = pd.to_numeric(col, errors="coerce")
        elif distinct <= 12:
            groups[str(name)] = col
    keep = list(measured)[:MAX_COLUMNS], list(groups)[:MAX_COLUMNS]
    return pd.DataFrame({k: measured[k] for k in keep[0]}), pd.DataFrame({k: groups[k] for k in keep[1]})


def _codes(col: pd.Series) -> np.ndarray:
    """Five equal-count bins for a measurement, plain codes for a category. Missing is -1."""
    if col.dtype.kind == "f" and col.nunique() > 12:
        return pd.qcut(col, 5, labels=False, duplicates="drop").fillna(-1).astype(int).to_numpy()
    return pd.factorize(col)[0]


def linked_pairs(measured: pd.DataFrame, groups: pd.DataFrame) -> tuple[float, int]:
    """Share of column pairs that are related beyond chance (1% false discovery rate)."""
    codes = [_codes(measured[c].astype(float)) for c in measured] + [_codes(groups[c]) for c in groups]
    p = []
    for i in range(len(codes)):
        for j in range(i):
            ok = (codes[i] >= 0) & (codes[j] >= 0)
            if ok.sum() < 200:
                continue
            grid = np.zeros((codes[i].max() + 1, codes[j].max() + 1))
            np.add.at(grid, (codes[i][ok], codes[j][ok]), 1)
            grid = grid[grid.sum(1) >= 10][:, grid.sum(0) >= 10]
            if min(grid.shape) < 2 or not (grid.sum(0).all() and grid.sum(1).all()):
                continue
            p.append(stats.chi2_contingency(grid, correction=False)[1])
    if not p:
        return float("nan"), 0
    p = np.sort(p)
    below = np.nonzero(p <= 0.01 * np.arange(1, len(p) + 1) / len(p))[0]
    return (below[-1] + 1) / len(p) if len(below) else 0.0, len(p)


def flat_measurements(measured: pd.DataFrame, seed: int = 0) -> list[str]:
    """Measurements spread evenly from lowest to highest, as a random number generator does."""
    rng = np.random.default_rng(seed)
    flat = []
    for name in measured:
        x = measured[name].dropna().to_numpy(float)
        if len(x) < 200 or np.unique(x).size < 20:
            continue
        step = np.min(np.diff(np.unique(x)))
        if (x.max() - x.min()) / step < 5000:                        # rounded values: spread each over its own step
            x = x + rng.uniform(0, step, len(x))
        if stats.kstest(x, "uniform", args=(x.min(), x.max() - x.min())).pvalue > 0.01:
            flat.append(name)
    return flat


def even_groups(groups: pd.DataFrame) -> list[str]:
    """Categories with equal numbers of people in each."""
    even = []
    for name in groups:
        counts = groups[name].value_counts()
        if counts.sum() >= 200 and stats.chisquare(counts).pvalue > 0.01:
            even.append(name)
    return even


def repeated_rows(table: pd.DataFrame) -> float:
    """Share of rows that are exact copies of an earlier row once ID columns are set aside."""
    keep = [c for c in table.columns if table[c].nunique(dropna=False) <= 0.95 * len(table)]
    if len(keep) < 8:
        return 0.0
    return float(table[keep].duplicated().mean())


def endless_decimals(measured: pd.DataFrame) -> list[str]:
    """Measurements stored with more digits than any clinic instrument gives."""
    long = []
    for name in measured:
        x = measured[name].dropna().to_numpy(float)
        if len(x) and np.mean(np.abs(x - np.round(x, 5)) > 1e-9) > 0.9:
            long.append(name)
    return long
