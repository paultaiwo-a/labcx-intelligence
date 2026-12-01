-- Fact and mart tables
-- NPS = % promoters (9-10) minus % detractors (0-6), on a -100 to +100 scale.
-- Satisfied = 4 or 5 on a 5-point scale; dissatisfied = 1 or 2.

CREATE OR REPLACE TABLE fact_survey_response AS
SELECT
  responseid AS response_id,
  account_id,
  CAST(recordeddate AS TIMESTAMP) AS recorded_at,
  org_type,
  role,
  lab_size,
  region,
  tenure,
  products_services,
  TRY_CAST(nps AS DOUBLE) AS nps,
  nps_group,
  TRY_CAST(csat AS DOUBLE) AS csat,
  TRY_CAST(buy_again AS DOUBLE) AS buy_again,
  considering_others,
  TRY_CAST(sat_product AS DOUBLE) AS sat_product,
  TRY_CAST(sat_expertise AS DOUBLE) AS sat_expertise,
  TRY_CAST(sat_speed AS DOUBLE) AS sat_speed,
  TRY_CAST(sat_communication AS DOUBLE) AS sat_communication,
  TRY_CAST(sat_ordering AS DOUBLE) AS sat_ordering,
  TRY_CAST(sat_pricing AS DOUBLE) AS sat_pricing,
  TRY_CAST(sat_website AS DOUBLE) AS sat_website,
  TRY_CAST(sat_service AS DOUBLE) AS sat_service,
  channel_used,
  interaction_topic,
  resolved_label,
  TRY_CAST(ces AS DOUBLE) AS ces,
  web_task_done,
  web_blockers,
  TRY_CAST(web_sat AS DOUBLE) AS web_sat,
  followup_ok,
  COALESCE(exclude_from_metrics, false) AS exclude_from_metrics,
  quality_reasons
FROM stg_survey;

CREATE OR REPLACE TABLE fact_text_code AS
SELECT
  source_id AS response_id,
  source_type,
  text,
  theme,
  sentiment,
  ambiguous,
  evidence,
  reason,
  coder,
  needs_review
FROM stg_text_codes;

CREATE OR REPLACE VIEW survey_valid AS
SELECT * FROM fact_survey_response WHERE exclude_from_metrics = false;

CREATE OR REPLACE TABLE mart_cx_kpis AS
SELECT
  COUNT(*) AS n,
  (AVG(CASE WHEN nps >= 9 THEN 1.0 ELSE 0.0 END) - AVG(CASE WHEN nps <= 6 THEN 1.0 ELSE 0.0 END)) * 100 AS nps,
  AVG(CASE WHEN nps >= 9 THEN 1.0 ELSE 0.0 END) AS promoter_share,
  AVG(CASE WHEN nps BETWEEN 7 AND 8 THEN 1.0 ELSE 0.0 END) AS passive_share,
  AVG(CASE WHEN nps <= 6 THEN 1.0 ELSE 0.0 END) AS detractor_share,
  AVG(CASE WHEN csat >= 4 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS csat_pct,
  AVG(CASE WHEN csat <= 2 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS dissatisfied_pct,
  AVG(csat) AS avg_csat,
  AVG(CASE WHEN buy_again >= 4 THEN 1.0 WHEN buy_again IS NOT NULL THEN 0.0 END) AS likely_to_rebuy_pct,
  AVG(CASE WHEN considering_others IN ('Definitely yes', 'Probably yes') THEN 1.0
           WHEN considering_others IS NOT NULL THEN 0.0 END) AS considering_others_pct,
  AVG(CASE WHEN resolved_label = 'Yes' THEN 1.0 WHEN resolved_label IS NOT NULL THEN 0.0 END) AS resolved_pct,
  AVG(CASE WHEN ces >= 4 THEN 1.0 WHEN ces IS NOT NULL THEN 0.0 END) AS easy_pct,
  AVG(ces) AS avg_ces
FROM survey_valid;

-- One row per (response, area) for the satisfaction grid.
CREATE OR REPLACE TABLE mart_area_satisfaction AS
WITH long AS (
  UNPIVOT survey_valid
  ON sat_product, sat_expertise, sat_speed, sat_communication,
     sat_ordering, sat_pricing, sat_website, sat_service
  INTO NAME area_key VALUE score
)
SELECT
  area_key,
  CASE area_key
    WHEN 'sat_product' THEN 'Product quality and reliability'
    WHEN 'sat_expertise' THEN 'Technical support expertise'
    WHEN 'sat_speed' THEN 'Speed of response'
    WHEN 'sat_communication' THEN 'Communication and updates'
    WHEN 'sat_ordering' THEN 'Ordering and delivery'
    WHEN 'sat_pricing' THEN 'Pricing and value'
    WHEN 'sat_website' THEN 'Website and documentation'
    WHEN 'sat_service' THEN 'Service and repair'
  END AS area,
  COUNT(score) AS n,
  AVG(CASE WHEN score >= 4 THEN 1.0 ELSE 0.0 END) AS satisfied_pct,
  AVG(CASE WHEN score = 3 THEN 1.0 ELSE 0.0 END) AS neutral_pct,
  AVG(CASE WHEN score <= 2 THEN 1.0 ELSE 0.0 END) AS dissatisfied_pct,
  AVG(score) AS avg_score
FROM long
WHERE score IS NOT NULL
GROUP BY area_key;

CREATE OR REPLACE TABLE mart_nps_by_resolution AS
SELECT
  resolved_label,
  COUNT(*) AS n,
  (AVG(CASE WHEN nps >= 9 THEN 1.0 ELSE 0.0 END) - AVG(CASE WHEN nps <= 6 THEN 1.0 ELSE 0.0 END)) * 100 AS nps,
  AVG(ces) AS avg_ces
FROM survey_valid
WHERE resolved_label IS NOT NULL
GROUP BY resolved_label;

CREATE OR REPLACE TABLE mart_survey_by_segment AS
WITH seg AS (
  SELECT 'org_type' AS dimension, org_type AS level, nps, csat, ces FROM survey_valid
  UNION ALL SELECT 'region', region, nps, csat, ces FROM survey_valid
  UNION ALL SELECT 'role', role, nps, csat, ces FROM survey_valid
  UNION ALL SELECT 'tenure', tenure, nps, csat, ces FROM survey_valid
  UNION ALL SELECT 'channel_used', channel_used, nps, csat, ces FROM survey_valid
)
SELECT
  dimension,
  level,
  COUNT(*) AS n,
  (AVG(CASE WHEN nps >= 9 THEN 1.0 ELSE 0.0 END) - AVG(CASE WHEN nps <= 6 THEN 1.0 ELSE 0.0 END)) * 100 AS nps,
  AVG(CASE WHEN csat >= 4 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS csat_pct,
  AVG(ces) AS avg_ces
FROM seg
WHERE level IS NOT NULL
GROUP BY 1, 2;

-- Website blockers: multi-select answers are comma-separated in the export.
CREATE OR REPLACE TABLE mart_web_blockers AS
WITH answered AS (
  SELECT response_id, web_blockers FROM survey_valid WHERE web_blockers IS NOT NULL
),
items AS (
  SELECT response_id, TRIM(UNNEST(STRING_SPLIT(web_blockers, ','))) AS blocker FROM answered
)
SELECT
  blocker,
  COUNT(DISTINCT response_id) AS n,
  COUNT(DISTINCT response_id) * 1.0 / (SELECT COUNT(*) FROM answered) AS share_of_answering
FROM items
GROUP BY blocker;

-- Comment themes by question, using the model coder and valid responses only.
CREATE OR REPLACE TABLE mart_comment_themes AS
SELECT
  c.source_type,
  c.theme,
  COUNT(*) AS n
FROM fact_text_code c
JOIN survey_valid s USING (response_id)
GROUP BY 1, 2;
