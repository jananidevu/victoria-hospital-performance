"""Checks for the project's reusable code. Run with:  pytest -q"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vichealth.loader import hm_to_minutes, fy_start, to_number  # noqa: E402
from vichealth.prepare import weighted, ed_four_hours  # noqa: E402
from vichealth.benchmark import kmeans, peer_scorecard  # noqa: E402


def test_time_parsing():
    assert hm_to_minutes("2 hrs 58 mins") == 178
    assert hm_to_minutes("45 mins") == 45
    assert hm_to_minutes("1 hr") == 60
    assert np.isnan(hm_to_minutes("NP"))


def test_financial_year_and_suppression():
    assert fy_start("2023–24") == 2023
    s = to_number(pd.Series([0.5, "NP", "n.a.", 3]))
    assert s.isna().sum() == 2 and s.iloc[0] == 0.5


def test_weighted_average_ignores_missing():
    df = pd.DataFrame({"g": ["a", "a", "a"], "v": [0.5, 1.0, np.nan], "w": [100, 300, 1000]})
    out = weighted(df, "v", "w", ["g"])
    assert abs(out.v.iloc[0] - 0.875) < 1e-12


def test_kmeans_separates_obvious_groups():
    X = np.vstack([np.zeros((10, 2)), np.ones((10, 2)) * 10])
    lab, _, _ = kmeans(X, 2)
    assert len(set(lab[:10])) == 1 and len(set(lab[10:])) == 1 and lab[0] != lab[-1]


def test_peer_gap_sign():
    p = pd.DataFrame({"reporting_unit": ["A"], "fy": [2025], "presentations": [1000],
                      "pct_4h_all": [0.6], "peer_pct_4h_all": [0.5], "pct_seen_on_time": [0.7],
                      "peer_pct_seen_on_time": [0.8], "pct_es_on_time": [np.nan], "peer_pct_es_on_time": [np.nan]})
    sc = peer_scorecard(p, 2025)
    assert round(sc.gap_4h.iloc[0]) == 10 and round(sc.gap_seen.iloc[0]) == -10 and round(sc.composite_gap.iloc[0]) == 0


def test_raw_extract_has_40_victorian_eds():
    f4 = ed_four_hours(ROOT / "data/raw")
    vic = f4[(f4.state == "VIC") & (f4.unit_type == "hospital") & (f4.fy == 2025) & (f4.cohort == "All patients")]
    assert vic.reporting_unit.nunique() == 40
    assert f4.pct_within_4h.dropna().between(0, 1).all()
