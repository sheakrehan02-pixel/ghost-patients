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
SURPRISE = -9        # a blended row must be this unlikely by luck (one in a billion)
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


def _places(x: np.ndarray) -> int:
    """Decimals that a column is stored with (13 stands for 'as many as the computer keeps')."""
    for k in range(13):
        if np.mean(np.abs(x - np.round(x, k)) <= 4 * np.spacing(np.abs(x)) + 1e-14) > 0.995:
            return k
    return 13


def _numbers(table: pd.DataFrame) -> pd.DataFrame:
    """Numeric columns, without IDs and without columns that repeat another one on a different scale."""
    out = {}
    for name in table.columns:
        if table[name].dtype == bool:
            continue
        x = pd.to_numeric(table[name], errors="coerce").replace([np.inf, -np.inf], np.nan)
        whole = np.allclose(x.dropna() % 1, 0)
        if x.notna().mean() < 0.95 or x.nunique() < 3 or (whole and x.nunique() > 0.95 * x.notna().sum()):
            continue
        out[str(name)] = x
    nums = pd.DataFrame(out).dropna()
    if nums.shape[1] < 2:
        return nums
    close = np.maximum(nums.corr().abs(), nums.rank().corr().abs()).to_numpy()
    keep: list[int] = []
    for j in range(nums.shape[1]):
        if all(close[j, k] < 0.98 for k in keep):
            keep.append(j)
    return nums.iloc[:, keep].drop_duplicates()


def blended_rows(table: pd.DataFrame, look: int = 200, pool: int = 10_000, seed: int = 0):
    """Share of rows that sit exactly on the straight line between two other rows.

    SMOTE, a common way to pad a small group, invents a row by picking two real ones and stopping
    part of the way between them. Every column then stops at the same fraction, which chance
    does not do once numbers have several decimals. Returns (share, columns used, example), where the
    example is (row, one parent, other parent, how far along), counting rows from 1 below the header.
    """
    nums = _numbers(table.sample(pool, random_state=seed) if len(table) > pool else table)
    if nums.shape[1] < 4 or len(nums) < 200:
        return float("nan"), nums.shape[1], None
    raw = nums.to_numpy(float)
    spread = raw.std(0)
    z = raw / spread
    # Only the invented row was rounded; its parents are exact. Whole-number columns are often chopped, not rounded.
    places = [_places(raw[:, j]) for j in range(raw.shape[1])]
    slack = np.array([0.5 * 10.0 ** -k for k in places]) / spread + 1e-13
    above = np.where(np.array(places) == 0, 2 * slack, slack)
    p, q = np.argsort([-nums[c].nunique() for c in nums])[:2]
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(z), min(look, len(z)), replace=False)
    where = {label: k + 1 for k, label in enumerate(table.index)}
    hits, example = 0, None
    for r in pick:
        d = z - z[r]
        idx = np.nonzero((np.abs(d[:, p]) > slack[p]) & (np.abs(d[:, q]) > slack[q]))[0]
        # Seen from the row, its two parents lie in exactly opposite directions. Match angles in two columns first.
        angle = np.arctan2(d[idx, q], d[idx, p])
        order = np.argsort(angle)
        idx, angle = idx[order], angle[order]
        tol = (above[p] + above[q]) / np.hypot(d[idx, p], d[idx, q]) + 1e-12
        first = np.nonzero(angle <= 0)[0]
        lo = np.searchsorted(angle, angle[first] + np.pi - tol[first])
        hi = np.searchsorted(angle, angle[first] + np.pi + tol[first])
        n = hi - lo
        if n.sum() == 0 or n.sum() > 200_000:                        # too coarse to tell parents from neighbours
            continue
        a = idx[np.repeat(first, n)]
        b = idx[np.concatenate([np.arange(s, e) for s, e in zip(lo, hi) if e > s])]
        da, db = d[a], d[b]
        gap = db - da
        moved = (np.abs(da) > slack) & (np.abs(db) > slack) & (np.abs(gap) > 1e-9)
        with np.errstate(divide="ignore", invalid="ignore"):
            e1, e2 = (-slack - da) / gap, (above - da) / gap
            moving = np.abs(gap) > 1e-9
            low = np.where(moving, np.minimum(e1, e2), -np.inf).max(1)
            high = np.where(moving, np.maximum(e1, e2), np.inf).min(1)
            luck = np.log10(np.where(moved, np.minimum(1, (slack + above) / np.abs(gap)), 1.0))
        fits = (low <= high) & (high > 0.02) & (low < 0.98) & (moving | (np.abs(da) <= above)).all(1)
        for k in np.nonzero(fits)[0]:
            # columns that moved by the same amount (one date stored twice) count once
            steps = np.round(gap[k] * spread, 6)
            _, once = np.unique(np.where(moved[k], steps, np.nan), return_index=True)
            once = [j for j in once if moved[k][j]]
            if len(once) < 4:
                continue
            odds = luck[k][once]
            if odds.sum() - odds.min() + 2 * np.log10(len(z)) < SURPRISE:
                hits += 1
                if example is None:
                    example = (where[nums.index[r]], where[nums.index[a[k]]], where[nums.index[b[k]]],
                               float((max(low[k], 0) + min(high[k], 1)) / 2))
                break
    return hits / len(pick), nums.shape[1], example
