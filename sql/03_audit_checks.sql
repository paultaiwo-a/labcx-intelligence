-- Audit / reconciliation checks

CREATE OR REPLACE TABLE audit_survey_reconcile AS
SELECT
  (SELECT COUNT(*) FROM fact_survey_response) AS raw_n,
  (SELECT COUNT(*) FROM fact_survey_response WHERE exclude_from_metrics = false) AS valid_n,
  (SELECT COUNT(*) FROM fact_survey_response WHERE exclude_from_metrics = true) AS flagged_n,
  (SELECT COUNT(*) FROM fact_survey_response) =
    (SELECT COUNT(*) FROM fact_survey_response WHERE exclude_from_metrics = false) +
    (SELECT COUNT(*) FROM fact_survey_response WHERE exclude_from_metrics = true) AS raw_equals_valid_plus_flagged;

CREATE OR REPLACE TABLE audit_join_rowcounts AS
SELECT
  (SELECT COUNT(*) FROM dim_account) AS dim_account_n,
  (SELECT COUNT(*) FROM mart_account_ops) AS mart_account_ops_n,
  (SELECT COUNT(*) FROM dim_account) = (SELECT COUNT(*) FROM mart_account_ops) AS account_grain_preserved;

CREATE OR REPLACE TABLE audit_value_ranges AS
SELECT
  (SELECT COUNT(*) FROM fact_ticket WHERE csat IS NOT NULL AND (csat < 1 OR csat > 5)) AS ticket_csat_oob,
  (SELECT COUNT(*) FROM fact_survey_response WHERE nps IS NOT NULL AND (nps < 0 OR nps > 10)) AS survey_nps_oob,
  (SELECT COUNT(*) FROM fact_survey_response WHERE csat IS NOT NULL AND (csat < 1 OR csat > 5)) AS survey_csat_oob,
  (SELECT COUNT(*) FROM fact_ticket WHERE resolved_at IS NOT NULL AND opened_at IS NOT NULL AND resolved_at < opened_at) AS resolved_before_opened;

CREATE OR REPLACE TABLE mart_ai_audit AS
SELECT
  coder,
  theme,
  COUNT(*) AS n,
  AVG(CASE WHEN needs_review THEN 1.0 ELSE 0.0 END) AS needs_review_rate,
  AVG(CASE WHEN ambiguous THEN 1.0 ELSE 0.0 END) AS ambiguous_rate
FROM fact_text_code
GROUP BY 1,2;
