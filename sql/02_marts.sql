-- Dimension and fact marts

CREATE OR REPLACE TABLE dim_account AS
SELECT
  account_id,
  org_type,
  region,
  account_type,
  annual_contract_value,
  tenure_months
FROM stg_accounts;

CREATE OR REPLACE TABLE fact_ticket AS
SELECT
  ticket_id,
  account_id,
  CAST(opened_at AS TIMESTAMP) AS opened_at,
  channel,
  queue,
  priority,
  subject,
  first_response_min,
  CAST(resolved_at AS TIMESTAMP) AS resolved_at,
  COALESCE(is_resolved, resolved_at IS NOT NULL) AS is_resolved,
  resolution_hours,
  CAST(reopened AS BOOLEAN) AS reopened,
  TRY_CAST(csat AS DOUBLE) AS csat,
  COALESCE(quality_flag, false) AS quality_flag
FROM stg_tickets
WHERE COALESCE(quality_flag, false) = false;

CREATE OR REPLACE TABLE fact_survey_response AS
SELECT
  responseid AS response_id,
  account_id,
  org_type,
  region,
  channel_used,
  products_services AS service_used,
  TRY_CAST(nps AS DOUBLE) AS nps,
  nps_group,
  TRY_CAST(csat AS DOUBLE) AS csat,
  TRY_CAST(ces AS DOUBLE) AS ces,
  resolved_label,
  comment,
  COALESCE(exclude_from_metrics, false) AS exclude_from_metrics,
  TRY_CAST(raked_weight AS DOUBLE) AS raked_weight,
  CAST(recordeddate AS TIMESTAMP) AS recorded_at
FROM stg_survey;

CREATE OR REPLACE TABLE fact_order AS
SELECT
  order_id,
  account_id,
  CAST(order_date AS DATE) AS order_date,
  product_category,
  amount_cad,
  days_late
FROM stg_orders;

CREATE OR REPLACE TABLE fact_text_code AS
SELECT
  source_id,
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

-- Account-grain operational rollup (aggregate first, then join — no row multiplication)
CREATE OR REPLACE TABLE mart_account_ops AS
WITH ticket_agg AS (
  SELECT
    account_id,
    COUNT(*) AS ticket_volume,
    AVG(CASE WHEN csat IS NOT NULL AND csat <= 2 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS low_csat_rate,
    MEDIAN(first_response_min) AS median_first_response_min
  FROM fact_ticket
  GROUP BY account_id
),
order_agg AS (
  SELECT
    account_id,
    COALESCE(SUM(amount_cad), 0) AS order_value_cad,
    COUNT(*) AS order_count
  FROM fact_order
  GROUP BY account_id
)
SELECT
  a.account_id,
  a.org_type,
  a.region,
  a.account_type,
  a.annual_contract_value,
  a.tenure_months,
  COALESCE(t.ticket_volume, 0) AS ticket_volume,
  t.low_csat_rate,
  t.median_first_response_min,
  COALESCE(o.order_value_cad, 0) AS order_value_cad,
  COALESCE(o.order_count, 0) AS order_count
FROM dim_account a
LEFT JOIN ticket_agg t ON a.account_id = t.account_id
LEFT JOIN order_agg o ON a.account_id = o.account_id;

CREATE OR REPLACE TABLE mart_cx_kpis AS
WITH ticket_kpis AS (
  SELECT
    'tickets' AS source,
    COUNT(*) AS n,
    AVG(CASE WHEN csat IS NOT NULL AND csat >= 4 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS csat_pct,
    AVG(csat) AS avg_csat,
    AVG(CASE WHEN csat IS NOT NULL AND csat <= 2 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS low_csat_rate,
    AVG(CASE WHEN is_resolved THEN 1.0 ELSE 0.0 END) AS resolution_rate,
    MEDIAN(first_response_min) AS median_first_response_min,
    AVG(CASE WHEN reopened AND is_resolved THEN 1.0 WHEN is_resolved THEN 0.0 END) AS reopen_rate,
    AVG(CASE WHEN csat IS NOT NULL THEN 1.0 ELSE 0.0 END) AS rating_rate,
    NULL::DOUBLE AS nps,
    NULL::DOUBLE AS ces
  FROM fact_ticket
),
survey_valid AS (
  SELECT * FROM fact_survey_response WHERE exclude_from_metrics = false
),
survey_kpis AS (
  SELECT
    'survey' AS source,
    COUNT(*) AS n,
    AVG(CASE WHEN csat >= 4 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS csat_pct,
    AVG(csat) AS avg_csat,
    AVG(CASE WHEN csat <= 2 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS low_csat_rate,
    NULL::DOUBLE AS resolution_rate,
    NULL::DOUBLE AS median_first_response_min,
    NULL::DOUBLE AS reopen_rate,
    NULL::DOUBLE AS rating_rate,
    (AVG(CASE WHEN nps >= 9 THEN 1.0 ELSE 0.0 END) - AVG(CASE WHEN nps <= 6 THEN 1.0 ELSE 0.0 END)) * 100 AS nps,
    AVG(ces) AS ces
  FROM survey_valid
)
SELECT * FROM ticket_kpis
UNION ALL
SELECT * FROM survey_kpis;

CREATE OR REPLACE TABLE mart_ticket_drivers AS
SELECT
  channel,
  priority,
  CASE
    WHEN first_response_min < 60 THEN '<1h'
    WHEN first_response_min < 240 THEN '1-4h'
    WHEN first_response_min < 1440 THEN '4-24h'
    ELSE '24h+'
  END AS response_time_band,
  COUNT(*) AS n_tickets,
  COUNT(csat) AS n_rated,
  AVG(CASE WHEN csat IS NOT NULL AND csat <= 2 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS low_csat_rate,
  AVG(csat) AS avg_csat
FROM fact_ticket
GROUP BY 1,2,3;

CREATE OR REPLACE TABLE mart_survey_by_segment AS
SELECT
  org_type,
  channel_used,
  COUNT(*) AS n,
  AVG(csat) AS avg_csat,
  AVG(CASE WHEN csat >= 4 THEN 1.0 WHEN csat IS NOT NULL THEN 0.0 END) AS csat_pct,
  (AVG(CASE WHEN nps >= 9 THEN 1.0 ELSE 0.0 END) - AVG(CASE WHEN nps <= 6 THEN 1.0 ELSE 0.0 END)) * 100 AS nps,
  AVG(ces) AS avg_ces
FROM fact_survey_response
WHERE exclude_from_metrics = false
GROUP BY 1,2;
