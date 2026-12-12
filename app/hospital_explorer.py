"""Victorian Hospital Performance Explorer.

Run from the repository root:
    streamlit run app/hospital_explorer.py
"""
from pathlib import Path

import altair as alt
import pandas as pd
import pydeck as pdk
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data/processed"
st.set_page_config(page_title="Victorian Hospital Performance Explorer", page_icon="🏥", layout="wide")
FY = lambda y: f"{y}–{str(y + 1)[2:]}"
LATEST = 2025


@st.cache_data
def load():
    panel = pd.read_csv(P / "vic_hospital_panel.csv")
    arche = pd.read_csv(P / "vic_hospital_archetypes_2025_26.csv")
    dirx = pd.read_csv(P / "vic_hospital_directory.csv")
    f4 = pd.read_csv(P / "ed_within_4_hours.csv")
    tm = pd.read_csv(P / "ed_time_in_ed.csv")
    return panel, arche, dirx, f4, tm


panel, arche, dirx, f4, tm = load()
ed_hospitals = sorted(panel.loc[panel.presentations.notna(), "reporting_unit"].unique())

st.title("🏥 Victorian Hospital Performance Explorer")
st.caption("Emergency department and elective surgery performance of Victorian public hospitals, 2011–12 to 2025–26. "
           "Source: AIHW MyHospitals (data version 9 Dec 2026). Peer averages are national averages for hospitals "
           "of the same AIHW peer group.")

tab1, tab2, tab3 = st.tabs(["Hospital scorecard", "Victoria vs other states", "Map"])

# ------------------------------------------------------------------ hospital scorecard
with tab1:
    default = ed_hospitals.index("Monash Medical Centre [Clayton]") if "Monash Medical Centre [Clayton]" in ed_hospitals else 0
    h = st.selectbox("Choose a hospital", ed_hospitals, index=default)
    hp = panel[panel.reporting_unit == h].sort_values("fy")
    now = hp[hp.fy == LATEST].iloc[0] if (hp.fy == LATEST).any() else hp.iloc[-1]
    a = arche.loc[arche.reporting_unit == h, "archetype"]
    st.markdown(f"**Peer group:** {now.peer_group} &nbsp;·&nbsp; **Archetype:** {a.iloc[0] if len(a) else 'n/a'} "
                f"&nbsp;·&nbsp; **ED presentations {FY(int(now.fy))}:** {now.presentations:,.0f}")

    def pp(v, peer):
        return None if pd.isna(v) or pd.isna(peer) else f"{(v - peer) * 100:+.0f} pp vs peers"

    c = st.columns(5)
    c[0].metric("Leave ED within 4 hrs", f"{now.pct_4h_all:.0%}", pp(now.pct_4h_all, now.peer_pct_4h_all))
    c[1].metric("…if admitted to a ward", f"{now.pct_4h_admitted:.0%}" if pd.notna(now.pct_4h_admitted) else "n/a")
    c[2].metric("Seen on time", f"{now.pct_seen_on_time:.0%}" if pd.notna(now.pct_seen_on_time) else "n/a",
                pp(now.pct_seen_on_time, now.peer_pct_seen_on_time))
    c[3].metric("Median time in ED", f"{now.median_minutes / 60:.1f} hrs" if pd.notna(now.median_minutes) else "n/a")
    c[4].metric("Elective surgery on time", f"{now.pct_es_on_time:.0%}" if pd.notna(now.pct_es_on_time) else "n/a",
                pp(now.pct_es_on_time, now.peer_pct_es_on_time))

    vic = f4[(f4.state == "VIC") & (f4.unit_type == "state") & (f4.cohort == "All patients")][["fy", "pct_within_4h"]]
    trend = pd.concat([
        hp[["fy", "pct_4h_all"]].rename(columns={"pct_4h_all": "value"}).assign(series=h.split(" [")[0]),
        hp[["fy", "peer_pct_4h_all"]].rename(columns={"peer_pct_4h_all": "value"}).assign(series="National peer average"),
        vic.rename(columns={"pct_within_4h": "value"}).assign(series="Victoria"),
    ]).dropna()
    trend["year"] = trend.fy.map(lambda y: FY(int(y)))
    left, right = st.columns([1.5, 1])
    with left:
        st.subheader("Leave ED within 4 hours, over time")
        st.altair_chart(alt.Chart(trend).mark_line(point=True, strokeWidth=2.5).encode(
            x=alt.X("year:N", title=None), y=alt.Y("value:Q", axis=alt.Axis(format="%"), title=None, scale=alt.Scale(zero=False)),
            color=alt.Color("series:N", scale=alt.Scale(range=["#257de0", "#999999", "#f47230"]), legend=alt.Legend(orient="top", title=None)),
            strokeDash=alt.condition(alt.datum.series == "National peer average", alt.value([5, 4]), alt.value([0])),
            tooltip=["series", "year", alt.Tooltip("value:Q", format=".0%")]).properties(height=320), width="stretch")
    with right:
        st.subheader(f"Peer-group ranking, {FY(LATEST)}")
        peers = panel[(panel.fy == LATEST) & (panel.peer_group == now.peer_group) & panel.pct_4h_all.notna()]
        peers = peers.assign(name=peers.reporting_unit.str.replace(r" \[.*\]", "", regex=True),
                             selected=peers.reporting_unit == h)
        st.altair_chart(alt.Chart(peers).mark_bar(cornerRadiusEnd=2).encode(
            y=alt.Y("name:N", sort="-x", title=None), x=alt.X("pct_4h_all:Q", axis=alt.Axis(format="%"), title="Leave ED within 4 hrs"),
            color=alt.condition(alt.datum.selected, alt.value("#257de0"), alt.value("#cfd8e3")),
            tooltip=["name", alt.Tooltip("pct_4h_all:Q", format=".0%")]).properties(height=320), width="stretch")
        st.caption("Victorian hospitals in the same peer group.")

# ------------------------------------------------------------------ state comparison
with tab2:
    measure = st.radio("Measure", ["Leave ED within 4 hours", "…admitted patients only", "Median time in ED (hours)"], horizontal=True)
    if measure == "Median time in ED (hours)":
        d = tm[tm.unit_type.isin(["state", "national"]) & (tm.cohort == "All patients")].assign(value=lambda x: x.median_minutes / 60)
        fmt = ".1f"
    else:
        coh = "All patients" if measure.startswith("Leave") else "Subsequently admitted patients"
        d = f4[f4.unit_type.isin(["state", "national"]) & (f4.cohort == coh)].rename(columns={"pct_within_4h": "value"})
        fmt = ".0%"
    d = d.assign(year=d.fy.map(lambda y: FY(int(y))), highlight=d.state.isin(["VIC", "AUS"]))
    base = alt.Chart(d).encode(x=alt.X("year:N", title=None),
                               y=alt.Y("value:Q", title=None, axis=alt.Axis(format=fmt), scale=alt.Scale(zero=False)),
                               detail="state:N", tooltip=["state", "year", alt.Tooltip("value:Q", format=fmt)])
    others = base.transform_filter(~alt.datum.highlight).mark_line(color="#dddddd", strokeWidth=1.5)
    hi = base.transform_filter(alt.datum.highlight).mark_line(point=True, strokeWidth=3).encode(
        color=alt.Color("state:N", scale=alt.Scale(domain=["VIC", "AUS"], range=["#257de0", "#555555"]), legend=alt.Legend(orient="top", title=None)))
    st.altair_chart((others + hi).properties(height=420), width="stretch")
    st.caption("Grey lines: other states and territories.")

# ------------------------------------------------------------------ map
with tab3:
    m = panel[panel.fy == LATEST][["reporting_unit", "peer_group", "pct_4h_all", "presentations"]].merge(dirx, on="reporting_unit")
    m = m.dropna(subset=["latitude", "longitude", "pct_4h_all"])

    def colour(v):  # orange (worse) -> blue (better)
        t = max(0.0, min(1.0, (v - 0.3) / 0.5))
        return [int(244 + (37 - 244) * t), int(114 + (125 - 114) * t), int(48 + (224 - 48) * t), 200]
    m["colour"] = m.pct_4h_all.map(colour)
    m["radius"] = (m.presentations ** 0.5) * 18
    m["label"] = m.apply(lambda r: f"{r.reporting_unit}: {r.pct_4h_all:.0%} within 4 hrs", axis=1)
    st.pydeck_chart(pdk.Deck(
        initial_view_state=pdk.ViewState(latitude=-37.4, longitude=145.0, zoom=6.2),
        layers=[pdk.Layer("ScatterplotLayer", m, get_position=["longitude", "latitude"], get_fill_color="colour",
                          get_radius="radius", pickable=True, stroked=True, get_line_color=[255, 255, 255], line_width_min_pixels=1)],
        tooltip={"text": "{label}"}))
    st.caption(f"Bubble size = ED presentations; colour = share leaving within 4 hours ({FY(LATEST)}), orange = lower, blue = higher.")
