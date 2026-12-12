"""Readers for AIHW MyHospitals data extracts (downloaded from the MyHospitals API).

Each MyHospitals Excel extract has a block of notes at the top, then a header row that
starts with 'Reporting unit'. Value columns are followed by empty footnote columns, and
suppressed values are shown as text codes such as 'NP' (not published) or 'n.a.'.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

SUPPRESSED = {"NP", "n.a.", "NA", "N/A", "..", "—", "-", "", "np", "<5"}


def _find_header(raw: pd.DataFrame) -> int:
    for i, v in raw.iloc[:60, 0].items():
        if isinstance(v, str) and v.strip() == "Reporting unit":
            return i
    raise ValueError("header row not found")


def read_extract(path: str | Path, sheet: str) -> pd.DataFrame:
    """Read one sheet of a MyHospitals extract into a clean DataFrame (snake_case columns)."""
    raw = pd.read_excel(path, sheet_name=sheet, header=None, dtype=object)
    h = _find_header(raw)
    cols = [str(c).strip() if pd.notna(c) else "" for c in raw.iloc[h]]
    keep = [i for i, c in enumerate(cols) if c]
    df = raw.iloc[h + 1:, keep].copy()
    df.columns = [snake(cols[i]) for i in keep]
    df = df.dropna(how="all")
    for c in df.columns:
        if df[c].dtype == object:
            df[c] = df[c].map(lambda v: v.strip() if isinstance(v, str) else v)
    return df.reset_index(drop=True)


def snake(s: str) -> str:
    s = s.lower().replace("%", "pct").replace("(", "").replace(")", "")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def to_number(s: pd.Series) -> pd.Series:
    """Convert a value column to float; suppressed codes become NaN."""
    return pd.to_numeric(s.map(lambda v: np.nan if (isinstance(v, str) and v.strip() in SUPPRESSED) else v),
                         errors="coerce")


def hm_to_minutes(v) -> float:
    """'2 hrs 58 mins' -> 178.0; '45 mins' -> 45.0; anything else -> NaN."""
    if not isinstance(v, str):
        return float(v) if isinstance(v, (int, float)) and not pd.isna(v) else np.nan
    h = re.search(r"(\d+)\s*hr", v)
    m = re.search(r"(\d+)\s*min", v)
    if not h and not m:
        return np.nan
    return (int(h.group(1)) if h else 0) * 60 + (int(m.group(1)) if m else 0)


def fy_start(year_label: str) -> int:
    """'2023–24' -> 2023 (the calendar year the financial year starts in)."""
    m = re.match(r"(\d{4})", str(year_label))
    return int(m.group(1)) if m else np.nan


def load_reporting_units(path: str | Path) -> pd.DataFrame:
    """Hospital directory from the MyHospitals API: code, name, state, LHN, coordinates."""
    units = json.load(open(path))["result"]
    rows = []
    for u in units:
        maps = {m["map_type"]["mapped_reporting_unit_code"]: m["mapped_reporting_unit"]
                for m in u.get("mapped_reporting_units", [])}
        rows.append({
            "reporting_unit_code": u["reporting_unit_code"],
            "reporting_unit": u["reporting_unit_name"],
            "unit_type": u["reporting_unit_type"]["reporting_unit_type_code"],
            "state": maps.get("STATE_MAPPING", {}).get("reporting_unit_code"),
            "lhn": maps.get("H_LHN", {}).get("reporting_unit_name"),
            "private": u.get("private"), "closed": u.get("closed"),
            "latitude": u.get("latitude"), "longitude": u.get("longitude"),
        })
    return pd.DataFrame(rows)
