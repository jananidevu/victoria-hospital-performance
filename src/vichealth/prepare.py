"""Turn the raw MyHospitals extracts into tidy, analysis-ready tables."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .loader import read_extract, to_number, hm_to_minutes, fy_start

ED_FILE = "myhospitals_emergency_department.xlsx"
ES_FILE = "myhospitals_elective_surgery.xlsx"

STATE_NAMES = {"NSW": "NSW", "Vic": "VIC", "Qld": "QLD", "WA": "WA", "SA": "SA", "Tas": "TAS",
               "NT": "NT", "ACT": "ACT", "NAT": "AUS"}
UNIT_TYPES = {"Hospital": "hospital", "Local Hospital Network": "lhn", "State": "state", "National": "national"}


def _common(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({
        "reporting_unit": df["reporting_unit"],
        "unit_type": df["reporting_unit_type"].map(UNIT_TYPES),
        "state": df["state"].map(STATE_NAMES),
        "peer_group": df.get("peer_group", pd.Series(np.nan, index=df.index)).replace("", np.nan),
        "year": df["year"],
        "fy": df["year"].map(fy_start).astype("Int64"),
    })
    return out


def ed_four_hours(raw_dir: str | Path) -> pd.DataFrame:
    d = read_extract(Path(raw_dir) / ED_FILE, "Time in ED - within 4 hrs")
    out = _common(d)
    out["cohort"] = d["patient_cohort"]
    out["presentations"] = to_number(d["number_of_presentations"])
    out["pct_within_4h"] = to_number(d["percentage_who_depart_ed_within_4_hrs"])
    out["peer_avg_pct_within_4h"] = to_number(d["peer_group_average"])
    return out


def ed_seen_on_time(raw_dir: str | Path) -> pd.DataFrame:
    d = read_extract(Path(raw_dir) / ED_FILE, "Patients seen on time")
    out = _common(d)
    out["triage"] = d["triage_category"].str.replace("-U", "-u", regex=False)
    out["presentations"] = to_number(d["number_of_presentations"])
    out["pct_seen_on_time"] = to_number(d["percentage_of_patients_seen_on_time"])
    out["peer_avg_pct_seen_on_time"] = to_number(d["peer_group_average"])
    return out


def ed_time(raw_dir: str | Path) -> pd.DataFrame:
    d = read_extract(Path(raw_dir) / ED_FILE, "Time in ED")
    out = _common(d)
    out["cohort"] = d["patient_cohort"]
    out["presentations"] = to_number(d["number_of_presentations"])
    out["median_minutes"] = d["median_time"].map(hm_to_minutes)
    out["p90_minutes"] = d["time_until_most_patients_90pct_depart_ed"].map(hm_to_minutes)
    out["peer_avg_p90_minutes"] = d["peer_group_average_90pct"].map(hm_to_minutes)
    return out


def es_urgency(raw_dir: str | Path) -> pd.DataFrame:
    d = read_extract(Path(raw_dir) / ES_FILE, "Urgency category")
    out = _common(d)
    out["urgency"] = d["urgency_category"].str.replace(" elective surgery", "", regex=False).str.capitalize()
    out["surgeries"] = to_number(d["number_of_surgeries"])
    out["median_wait_days"] = to_number(d["median_waiting_time_days"])
    out["peer_median_wait_days"] = to_number(d["peer_group_median_days"])
    out["pct_on_time"] = to_number(d["percentage_of_surgeries_within_recommended_time"])
    out["peer_avg_pct_on_time"] = to_number(d["peer_group_average"])
    return out


def es_specialty(raw_dir: str | Path) -> pd.DataFrame:
    d = read_extract(Path(raw_dir) / ES_FILE, "Specialty of surgeon")
    out = _common(d)
    out["specialty"] = d["surgical_specialty"]
    out["surgeries"] = to_number(d["number_of_surgeries"])
    out["median_wait_days"] = to_number(d["median_waiting_time_days"])
    out["pct_over_365"] = to_number(d["percentage_who_waited_more_than_365_days_for_surgery"])
    out["peer_avg_pct_over_365"] = to_number(d["peer_group_average"])
    return out


def weighted(df: pd.DataFrame, value: str, weight: str, by: list[str]) -> pd.DataFrame:
    """Weighted average of `value` by `weight` within groups (ignores rows with either missing)."""
    ok = df[[value, weight]].notna().all(axis=1)
    g = df[ok].assign(_w=df[ok][value] * df[ok][weight]).groupby(by)
    return (g["_w"].sum() / g[weight].sum()).rename(value).reset_index()
