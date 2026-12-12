# Data dictionary

Raw extracts are in `data/raw/`. All processed files are produced by the notebooks. Percentages are stored as
proportions (0.53 = 53%). `fy` is the calendar year a financial year starts in (2025 = 2025–26).

## Raw files (`data/raw/`)

| File | Description |
|---|---|
| `myhospitals_emergency_department.xlsx` | AIHW MyHospitals ED extract (sheets: Patients seen on time, Time in ED – within 4 hrs, Time in ED, Presentations) |
| `myhospitals_elective_surgery.xlsx` | AIHW MyHospitals elective surgery extract (sheets: Urgency category, Specialty of surgeon, Intended procedure) |
| `myhospitals_reporting_units.json` | MyHospitals API list of reporting units (hospitals, LHNs, states) with coordinates and mappings |

## Common columns (all processed AIHW tables)

| Column | Description |
|---|---|
| reporting_unit | Hospital, local hospital network, state or "National" |
| unit_type | `hospital`, `lhn`, `state` or `national` |
| state | NSW, VIC, QLD, WA, SA, TAS, NT, ACT or AUS |
| peer_group | AIHW hospital peer group (e.g. Major hospitals, Large regional hospitals) |
| year | Financial year label, e.g. 2025–26 |
| fy | Start year of the financial year (integer) |

## Processed files (`data/processed/`)

### `ed_within_4_hours.csv`
`cohort` (All patients / Subsequently admitted patients / Not subsequently admitted patients / triage category),
`presentations`, `pct_within_4h`, `peer_avg_pct_within_4h`.

### `ed_seen_on_time.csv`
`triage` (Resuscitation, Emergency, Urgent, Semi-urgent, Non-urgent), `presentations`, `pct_seen_on_time`,
`peer_avg_pct_seen_on_time`.

### `ed_time_in_ed.csv`
`cohort`, `presentations`, `median_minutes`, `p90_minutes` (time until 90% of patients had left),
`peer_avg_p90_minutes`.

### `es_by_urgency.csv`
`urgency` (Urgent ≤30 days, Semi-urgent ≤90 days, Non-urgent ≤365 days), `surgeries`, `median_wait_days`,
`peer_median_wait_days`, `pct_on_time`, `peer_avg_pct_on_time`.

### `es_by_specialty.csv`
`specialty`, `surgeries`, `median_wait_days`, `pct_over_365`, `peer_avg_pct_over_365`.

### `vic_hospital_directory.csv`
`reporting_unit_code`, `reporting_unit`, `state`, `lhn`, `latitude`, `longitude`.

### `vic_hospital_panel.csv`
One row per Victorian hospital × year: `presentations`, `pct_4h_all`, `pct_4h_admitted`, `pct_4h_not_admitted`,
`peer_pct_4h_all`, `admit_share`, `pct_seen_on_time` (triage-weighted), `peer_pct_seen_on_time`, `median_minutes`,
`p90_minutes`, `pct_es_on_time` (urgency-weighted), `peer_pct_es_on_time`, `surgeries`.

### `vic_hospital_scorecard_2025_26.csv`
Latest-year scorecard: core measures plus `gap_4h`, `gap_seen`, `gap_es` (percentage points vs national peer average)
and `composite_gap`.

### `vic_hospital_archetypes_2025_26.csv`
`reporting_unit`, `peer_group`, `archetype` (k-means cluster label).
