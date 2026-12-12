# Project Scope: Where Do Victorian Public Hospitals Get Stuck?

**Author:** Janani Devu · **Version:** 1.0 (December 2026) · **Status:** Complete

---

## 1. Background and motivation

Victorian emergency departments are in the news every winter: ambulance ramping, patients waiting on trolleys,
"code yellow" declarations. At the same time, the state ran a large program to clear the elective surgery backlog left
by COVID. I wanted to answer a simple question with public data: **is the hospital system overloaded everywhere, or
is it stuck at one specific point?**

My background shapes the approach. I work in warehouse logistics, where you diagnose a slow operation by asking where
work *queues*, not just how much work arrives. The same thinking applies to patient flow: arrivals → triage →
treatment → admission or discharge. This project applies that flow lens (including Little's Law) to 15 years of
AIHW hospital data.

## 2. Stakeholders and decisions

| | |
|---|---|
| **Primary stakeholder** | Hospital performance / system-improvement team (e.g. a state health department or health service executive) |
| **Secondary** | Hospital ED and patient-flow managers; health policy analysts; health insurers interested in public-system access |
| **Decisions supported** | Where to target improvement effort (ED front door vs inpatient flow vs elective capacity); which hospitals to learn from or support; which surgical specialties still need extra capacity |

## 3. Business questions

| # | Question | Where answered |
|---|---|---|
| Q1 | How has Victoria's ED and elective surgery performance changed since 2011–12, and how does it compare with other states? | Notebook 02 |
| Q2 | Is the ED decline driven by more patients arriving, or by patients staying longer? | Notebook 03 |
| Q3 | Which patients' time in ED has grown most, and what does that say about the bottleneck? | Notebook 03 |
| Q4 | Did hospitals with faster demand growth decline more? | Notebook 03 |
| Q5 | Compared fairly with similar hospitals, which Victorian hospitals perform better or worse? | Notebook 04 |
| Q6 | Which hospitals are persistently below their peers? | Notebook 04 |
| Q7 | Are there distinct performance "archetypes" that need different fixes? | Notebook 04 |
| Q8 | Which surgical specialties still have the longest waits? | Notebook 05 |

## 4. Scope

**In scope**
- All Victorian public hospitals that report to AIHW MyHospitals: 40 with emergency departments and 55 that report
  elective surgery
- Financial years 2011–12 to 2025–26
- ED: 4-hour departure (all, admitted, discharged), seen on time by triage, median and 90th percentile time in ED
- Elective surgery: on-time % by urgency, median wait and % waiting over a year by specialty
- Other states and Australia for context
- Peer-group benchmarking, persistence analysis, k-means clustering
- An interactive Streamlit dashboard

**Out of scope**
- Patient-level data, and any private, commercial or non-public data. This project uses only public AIHW data and no
  data from any employer, university or industry partner
- Bed numbers, ward occupancy and staffing (not available at this granularity in MyHospitals)
- Private hospitals, mental health, outpatient care, clinical outcomes and safety measures
- Causal claims about specific policies

## 5. Data sources

| Source | Content | Access |
|---|---|---|
| AIHW MyHospitals: emergency department data extract | 4-hour departure, seen on time, time in ED; hospital/LHN/state/national × year × cohort/triage | MyHospitals API `measure-downloads/myh-ed` |
| AIHW MyHospitals: elective surgery data extract | Waits by urgency category and by surgical specialty | MyHospitals API `measure-downloads/myh-es` |
| AIHW MyHospitals: reporting units | Hospital directory: state, LHN, latitude/longitude | MyHospitals API `reporting-units` |

Data version: 9 December 2026. AIHW suppresses small values (`NP`) to protect privacy.

## 6. Key definitions and assumptions

| Item | Definition / assumption |
|---|---|
| 4-hour measure | % of ED presentations that depart (admitted, discharged, transferred) within 4 hours of arrival |
| Seen on time | % whose clinical care starts within the benchmark time for their triage category |
| ED load | Presentations × median time in ED (a Little's-Law indicator of patient-hours, not an exact count) |
| Peer gap | Hospital value minus the **national** AIHW peer-group average, in percentage points |
| Composite gap | Simple average of available gaps (4-hour, seen on time, elective on time) |
| Persistent gap | More than 5 pp below peers on 4-hour performance in each of the last 3 years |
| Aggregation | Weighted by presentations / surgeries; suppressed cells excluded, never treated as zero |

## 7. Success criteria

| Criterion | Target | Result |
|---|---|---|
| Data quality | No duplicates; values in range; hospitals reconcile to state totals | ✅ Hospitals cover ~98% of state ED presentations |
| Clear diagnosis | Separate the demand effect from the flow effect | ✅ ~65% of the extra ED load comes from longer stays |
| Fair comparison | Benchmark against peer groups, not raw league tables | ✅ Peer-gap scorecard for 38 hospitals |
| Actionable output | Interactive tool for any Victorian hospital | ✅ Streamlit explorer with scorecard, state comparison and map |
| Reproducible | Tested code, documented data | ✅ `src/` package with pytest, data dictionary |

## 8. Limitations and future work

- MyHospitals does not publish ward occupancy, bed numbers or discharge times by hospital, so exit block is
  *inferred* from the admitted vs discharged gap, not measured directly.
- Peer averages are national. Victorian funding models and case-mix differences are not adjusted for.
- Medians hide the long tail; the 90th percentile is shown where available.
- **Future work:** add bed-day and length-of-stay data to test exit block directly; add ambulance offload times
  (Ambulance Victoria); forecast 4-hour performance under different bed-capacity scenarios.
