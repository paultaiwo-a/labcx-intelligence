# Data lineage

```
data/raw/qualtrics/labcx_qualtrics_export.csv
        └─► src/ingest_qualtrics.py ─► survey_responses.csv
                └─► quality_flags / bias_check ─► survey_responses_weighted.csv

data/raw/tickets/support_tickets.csv  (generated, fixed seed)
        └─► src/ingest_tickets.py ─► tickets.csv ─► tickets_qc.csv

data/synthetic/accounts.csv + orders.csv  (generated, seed=42)
        └─► DuckDB staging

Open text (ticket subjects + survey comments)
        ├─► baseline_rules.py ─► text_codes_baseline.csv
        └─► code_comments_llm.py ─► text_codes.csv + llm_run_log.csv

DuckDB sql/01→03 ─► mart_*.csv + audit_*.csv
        └─► models.py ─► drivers, risk, segments
                └─► dashboard.py ─► figures / Streamlit
```

## Licences / honesty

- Qualtrics export: collected for this portfolio project
- Tickets / CRM / ERP: simulated with a fixed seed for reproducibility (ticket subjects are software-support style text used as operational VoC volume)
