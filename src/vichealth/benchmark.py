"""Hospital-level panels, peer-group benchmarking and performance archetypes."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .prepare import weighted

ADM, NOT_ADM, ALL = "Subsequently admitted patients", "Not subsequently admitted patients", "All patients"


def hospital_panel(f4: pd.DataFrame, so: pd.DataFrame, tm: pd.DataFrame, eu: pd.DataFrame,
                   state: str = "VIC") -> pd.DataFrame:
    """One row per hospital-year with the core ED and elective surgery measures."""
    h4 = f4[(f4.state == state) & (f4.unit_type == "hospital")]
    p = h4.pivot_table(index=["reporting_unit", "peer_group", "fy"], columns="cohort",
                       values=["pct_within_4h", "presentations", "peer_avg_pct_within_4h"])
    panel = pd.DataFrame({
        "presentations": p[("presentations", ALL)],
        "pct_4h_all": p[("pct_within_4h", ALL)],
        "pct_4h_admitted": p[("pct_within_4h", ADM)],
        "pct_4h_not_admitted": p[("pct_within_4h", NOT_ADM)],
        "peer_pct_4h_all": p[("peer_avg_pct_within_4h", ALL)],
    })
    panel["admit_share"] = p[("presentations", ADM)] / p[("presentations", ALL)]

    hs = so[(so.state == state) & (so.unit_type == "hospital")]
    seen = weighted(hs, "pct_seen_on_time", "presentations", ["reporting_unit", "fy"])
    peer_seen = weighted(hs.dropna(subset=["peer_avg_pct_seen_on_time"]), "peer_avg_pct_seen_on_time",
                         "presentations", ["reporting_unit", "fy"])
    ht = tm[(tm.state == state) & (tm.unit_type == "hospital") & (tm.cohort == ALL)]
    times = ht[["reporting_unit", "fy", "median_minutes", "p90_minutes"]]
    he = eu[(eu.state == state) & (eu.unit_type == "hospital")]
    es_on = weighted(he, "pct_on_time", "surgeries", ["reporting_unit", "fy"]).rename(columns={"pct_on_time": "pct_es_on_time"})
    es_peer = weighted(he.dropna(subset=["peer_avg_pct_on_time"]), "peer_avg_pct_on_time", "surgeries",
                       ["reporting_unit", "fy"]).rename(columns={"peer_avg_pct_on_time": "peer_pct_es_on_time"})
    es_n = he.groupby(["reporting_unit", "fy"])["surgeries"].sum().rename("surgeries").reset_index()

    out = panel.reset_index()
    for extra in (seen, peer_seen, times, es_on, es_peer, es_n):
        out = out.merge(extra, on=["reporting_unit", "fy"], how="left")
    return out.rename(columns={"pct_seen_on_time": "pct_seen_on_time", "peer_avg_pct_seen_on_time": "peer_pct_seen_on_time"})


def peer_scorecard(panel: pd.DataFrame, fy: int) -> pd.DataFrame:
    """Gap to peer-group average (percentage points) on three access measures, plus a composite.

    Positive = better than similar hospitals. Using the AIHW peer-group averages makes the comparison
    fair: a small rural hospital is compared with other small hospitals, not with major trauma centres.
    """
    y = panel[(panel.fy == fy) & (panel.presentations.notna())].copy()
    y["gap_4h"] = (y.pct_4h_all - y.peer_pct_4h_all) * 100
    y["gap_seen"] = (y.pct_seen_on_time - y.peer_pct_seen_on_time) * 100
    y["gap_es"] = (y.pct_es_on_time - y.peer_pct_es_on_time) * 100
    y["composite_gap"] = y[["gap_4h", "gap_seen", "gap_es"]].mean(axis=1, skipna=True)
    return y.sort_values("composite_gap", ascending=False)


def persistent_flags(panel: pd.DataFrame, years: list[int], threshold_pp: float = -5) -> pd.DataFrame:
    """Hospitals more than |threshold| pp below their peer group on 4-hour performance in every listed year."""
    g = panel[panel.fy.isin(years)].assign(gap=lambda d: (d.pct_4h_all - d.peer_pct_4h_all) * 100)
    w = g.pivot_table(index=["reporting_unit", "peer_group"], columns="fy", values="gap")
    w["years_below"] = (w[years] < threshold_pp).sum(axis=1)
    return w.sort_values("years_below", ascending=False)


def kmeans(X: np.ndarray, k: int, seed: int = 0, n_init: int = 25, iters: int = 200):
    """Small, dependency-free k-means (Lloyd's algorithm, best of n_init random starts)."""
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(n_init):
        c = X[rng.choice(len(X), k, replace=False)]
        for _ in range(iters):
            lab = ((X[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
            new = np.array([X[lab == j].mean(0) if (lab == j).any() else c[j] for j in range(k)])
            if np.allclose(new, c):
                break
            c = new
        inertia = ((X - c[lab]) ** 2).sum()
        if best is None or inertia < best[2]:
            best = (lab, c, inertia)
    return best
