# 🏥 Where Do Victorian Public Hospitals Get Stuck?

**A patient-flow analysis of emergency department and elective surgery performance across Victoria's public hospitals,
2011–12 to 2025–26.** 15 years of AIHW data, a logistics-style bottleneck analysis, fair peer benchmarking of 40 EDs,
performance archetypes, and an interactive explorer.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-analysis-150458?logo=pandas)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest%20passing-2ea44f)
![Data](https://img.shields.io/badge/data-AIHW%20MyHospitals%20API-0B5394)

---

## 1. Why I built this

Every winter the news shows the same picture in Victoria: ambulances ramped outside EDs and patients waiting on
trolleys. At the same time, the state was clearing a huge COVID-era elective surgery backlog. I wanted to know whether
the hospital system is **overloaded everywhere**, or **stuck at one specific point**.

I work in warehouse logistics, where you find a bottleneck by asking where work *queues*, not just how much work
arrives. Patients flow through a hospital the same way goods flow through a warehouse: arrivals → triage →
treatment → admitted to a ward, or sent home. So I applied that flow thinking, including **Little's Law**, to 15 years
of public hospital data.

## 2. The question and who it's for

| | |
|---|---|
| **Stakeholder** | Hospital performance / system-improvement team (state health department, health service executive) |
| **Decision** | Where to target improvement: the ED front door, inpatient flow, or elective surgery capacity, and which hospitals to learn from or support |
| **Data** | AIHW MyHospitals via its public API (data version 9 Dec 2026). Public data only |

Full scope, definitions and success criteria: **[docs/project_scope.md](docs/project_scope.md)**

## 3. Results at a glance

| Question | Answer |
|---|---|
| How bad is it? | The share of ED patients leaving within 4 hours fell from **71% (2016–17) to 50% (2025–26)**, in line with the national trend. |
| More patients, or longer stays? | Presentations rose **18%**, but ED load (arrivals × time) rose **60%**. **About two-thirds of the extra load comes from patients staying longer.** |
| Who is waiting? | **Patients who need a ward bed.** Only 34% leave the ED within 4 hours. Their median stay rose from 3.9 to 5.8 hours, and 1 in 10 wait more than 18 hours. |
| Is it local or system-wide? | **System-wide.** None of 38 Victorian EDs improved, and hospitals with faster demand growth did *not* decline more (r = +0.27). |
| Front door or exit? | Patients are being **seen** on time more often since 2022–23, yet 4-hour performance kept falling. **The block is at the exit.** |
| Elective surgery? | **Recovered.** Patients waiting over a year fell from 9.6% to 3.3%, better than the national 5.6%. ENT, orthopaedics and ophthalmology still wait longest. |
| Which hospitals do well? | Compared fairly with similar hospitals nationally, **25 of 38** beat their peers, including big ones like Monash Medical Centre and Dandenong. **10** have been below peers three years running. |

## 4. Key visuals

**Victoria's 4-hour ED performance vs other states**

![Four-hour trend](images/01_four_hour_trend.png)

**Little's Law view: ED load has grown more than three times faster than arrivals**

![ED load](images/04_ed_load_decomposition.png)

**The delay is concentrated in patients waiting for a ward bed**

![Time in ED by outcome](images/05_time_in_ed_by_outcome.png)

**Every Victorian ED declined, whatever its demand growth**

![Demand vs decline](images/06_demand_growth_vs_decline.png)

**Four performance archetypes, each needing a different fix**

![Archetypes](images/08_archetypes.png)

**Elective surgery: the recovery story**

![Elective recovery](images/03_elective_surgery_recovery.png)

## 5. Interactive explorer

Pick any Victorian public hospital to see its scorecard against national peers, its 15-year trend, its ranking within
its peer group and its archetype. There is also a state comparison and a map.

![Hospital explorer](images/11_hospital_explorer_app.png)

```bash
streamlit run app/hospital_explorer.py
```

## 6. Approach

| Stage | Notebook | What I did |
|---|---|---|
| **1. Data preparation** | [01_data_preparation](notebooks/01_data_preparation.ipynb) | Pulled the ED and elective surgery extracts and the hospital directory from the **MyHospitals API**. Parsed messy Excel layouts (notes, footnote columns, `NP` suppression codes, "2 hrs 58 mins" text times) into 5 tidy tables. Ran QA checks, including a reconciliation of hospitals to state totals. |
| **2. Trends** | [02_victoria_vs_australia](notebooks/02_victoria_vs_australia.ipynb) | Compared Victoria with every state on 4-hour departure, seen on time by triage, admitted vs sent-home patients, and elective surgery waits. |
| **3. Bottleneck** | [03_patient_flow_bottleneck](notebooks/03_patient_flow_bottleneck.ipynb) | Used **Little's Law** to split ED load growth into arrivals vs time, compared time-in-ED distributions by outcome, and tested demand growth vs decline across 38 hospitals. |
| **4. Benchmarking** | [04_hospital_benchmarking](notebooks/04_hospital_benchmarking.ipynb) | Built a **peer-adjusted scorecard** (gap to national peer-group average), flagged persistent under-performance, and **clustered hospitals into archetypes** with k-means (implemented from scratch). |
| **5. Elective surgery** | [05_elective_surgery](notebooks/05_elective_surgery.ipynb) | Compared waits by specialty before, during and after COVID, and benchmarked hospital timeliness against peers. |

**Beyond the notebooks:**
- Reusable, tested Python package [`src/vichealth/`](src/vichealth): API extract loader, tidy-table builders, weighted
  aggregation, peer benchmarking, clustering (`pytest`: 6 tests).
- Suppressed values handled properly: weighted averages exclude `NP` cells instead of treating them as zero.
- A one-page **[executive summary](reports/executive_summary.md)** with recommendations.

## 7. Recommendations

1. **Target inpatient flow, not just the ED.** The data points to exit block: ward capacity, length of stay and discharge
   timing. More ED staff alone won't clear it.
2. **Report admitted-patient 4-hour performance as a headline measure.** It shows the bottleneck that the overall
   figure hides.
3. **Match fixes to archetypes.** Exit-blocked hospitals need bed and discharge work. Front-door-pressure hospitals need
   ED staffing. Small hospitals need faster transfers.
4. **Keep elective surgery capacity aimed at ENT, orthopaedics and ophthalmology.**

## 8. Data

| Source | Content | Period |
|---|---|---|
| AIHW MyHospitals: ED extract (API) | 4-hour departure, seen on time, time in ED by hospital/state/cohort | 2011–12 to 2025–26 |
| AIHW MyHospitals: elective surgery extract (API) | Waits by urgency and surgical specialty | 2011–12 to 2025–26 |
| AIHW MyHospitals: reporting units (API) | Hospital directory with coordinates | Current |

Source: Australian Institute of Health and Welfare, [MyHospitals](https://www.aihw.gov.au/hospitals). Column
definitions: [docs/data_dictionary.md](docs/data_dictionary.md). **Only public data is used.** No data from any
employer, university or industry partner.

## 9. Limitations

- Ward occupancy and discharge times aren't published at hospital level, so exit block is **inferred** from the
  admitted vs sent-home gap rather than measured directly.
- Peer averages are national and don't adjust for Victorian funding models or case-mix.
- The Little's Law load uses **median** time, so it is an indicator, not an exact count of patient-hours.
- Clusters describe patterns and don't explain causes.

## Repository structure

```
victoria-hospital-performance/
├── app/hospital_explorer.py            # Streamlit dashboard
├── data/
│   ├── raw/                            # AIHW MyHospitals extracts + hospital directory (API)
│   └── processed/                      # tidy tables, hospital panel, scorecard, archetypes
├── docs/
│   ├── project_scope.md
│   └── data_dictionary.md
├── images/
├── notebooks/                          # 01 → 05, run in order
├── reports/executive_summary.md
├── src/vichealth/                      # reusable, tested package
├── tests/test_vichealth.py
└── requirements.txt
```

## How to run

```bash
git clone https://github.com/jananidevu/victoria-hospital-performance.git
cd victoria-hospital-performance
pip install -r requirements.txt
jupyter notebook notebooks/           # run 01 → 05 in order
streamlit run app/hospital_explorer.py
pytest -q
```

---

**Janani Devu** · Master of Data Science, RMIT University ·
[LinkedIn](https://www.linkedin.com/in/janani-devu-861b84224) · jananidevu@gmail.com
