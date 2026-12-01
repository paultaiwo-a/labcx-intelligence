### Data dictionary

Main analyst tables (DuckDB / CSV under `data/processed/` after build).

#### `fact_survey_response` (one row per response)

| Column | Source | Notes |
| --- | --- | --- |
| response_id | ResponseId | Falls back to `row_00001`... if the export leaves it blank |
| account_id | ExternalReference | Customer account; one account can answer more than once |
| org_type, role, lab_size, region, tenure | Q1, Q2, Q3, Q5, Q6 | Profile |
| products_services | Q4 | Multi-select, comma-separated |
| nps | Q8_1 | 0-10 likelihood to recommend |
| nps_group | Q8_1 | detractor (0-6), passive (7-8), promoter (9-10) |
| csat | Q9 | Overall satisfaction, 1-5 |
| buy_again | Q10 | Likelihood to buy again, 1-5 |
| considering_others | Q11 | Considering other suppliers (text) |
| sat_product ... sat_service | Q12_1 to Q12_8 | Satisfaction by area, 1-5; "Not applicable" is missing |
| channel_used, interaction_topic | Q13, Q14 | Most recent interaction |
| resolved_label | Q15 | Yes / Partly / Still in progress / No |
| ces | Q16 | Ease, 1 (extremely difficult) to 5 (extremely easy) |
| web_task_done, web_blockers, web_sat | Q17, Q18, Q19 | Website task, blockers (multi-select), satisfaction |
| followup_ok | Q23 | Agreed to follow-up |
| exclude_from_metrics | QC | True for partial, speeder, failed attention check |
| quality_reasons | QC | All flags, pipe-separated |

#### Other tables

| Table | Grain |
| --- | --- |
| `fact_text_code` | One coded comment (response x question) |
| `mart_cx_kpis` | One row of headline KPIs on valid responses |
| `mart_area_satisfaction` | One row per service area |
| `mart_nps_by_resolution` | One row per resolution answer |
| `mart_survey_by_segment` | NPS / CSAT / CES by profile segment |
| `mart_web_blockers` | One row per website blocker |
| `mart_comment_themes` | Theme counts per question |
| `mart_ai_audit` | Theme counts by coder with review rates |
| `audit_*` | Reconcile and value-range checks |

KPI formulas are commented in `sql/02_marts.sql`.
