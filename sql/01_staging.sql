-- Staging tables over tidy CSV inputs (survey only)

CREATE OR REPLACE TABLE stg_survey AS
SELECT * FROM read_csv_auto('data/processed/survey_responses_qc.csv', header=true);

CREATE OR REPLACE TABLE stg_text_codes AS
SELECT * FROM read_csv_auto('data/processed/text_codes.csv', header=true);
