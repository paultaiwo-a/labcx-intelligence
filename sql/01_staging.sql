-- Staging views over tidy CSV inputs

CREATE OR REPLACE TABLE stg_accounts AS
SELECT * FROM read_csv_auto('data/synthetic/accounts.csv', header=true);

CREATE OR REPLACE TABLE stg_orders AS
SELECT * FROM read_csv_auto('data/synthetic/orders.csv', header=true);

CREATE OR REPLACE TABLE stg_tickets AS
SELECT * FROM read_csv_auto('data/processed/tickets_qc.csv', header=true);

CREATE OR REPLACE TABLE stg_survey AS
SELECT * FROM read_csv_auto('data/processed/survey_responses_weighted.csv', header=true);

CREATE OR REPLACE TABLE stg_text_codes AS
SELECT * FROM read_csv_auto('data/processed/text_codes.csv', header=true);
