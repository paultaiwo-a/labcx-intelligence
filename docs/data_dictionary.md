### Data dictionary

Main analyst tables (DuckDB / CSV exports under `data/processed/` after build).

#### `fact_survey_response`

| Column | Notes |
| --- | --- |
| response_id | Qualtrics ResponseId |
| account_id | Join key to CRM |
| org_type, region, channel_used | Segments |
| nps, csat, ces | Scored measures |
| exclude_from_metrics | QC exclusion flag |
| raked_weight | Simple mix weight vs CRM |
| comment | Open text |

#### `fact_ticket`

| Column | Notes |
| --- | --- |
| ticket_id, account_id | Keys |
| channel, queue, priority | Ops dims |
| first_response_min | Minutes to first reply |
| csat | 1–5 or missing |
| is_resolved, reopened | Ops outcomes |
| subject | Open text for coding |

#### Other tables

| Table | Grain |
| --- | --- |
| `dim_account` | One row per account |
| `fact_order` | Orders |
| `fact_text_code` | Coded text (theme, evidence, coder) |
| `mart_cx_kpis` | Survey vs ticket headline KPIs |
| `mart_ticket_drivers` | Low CSAT by channel / priority / response band |
| `mart_low_csat_risk` | Scored open tickets |
| `mart_ai_audit` | Theme counts by coder |
| `audit_*` | Reconcile / range / join checks |

KPI formulas: see comments in `sql/02_marts.sql` and the codebook in `docs/codebook.md`.
