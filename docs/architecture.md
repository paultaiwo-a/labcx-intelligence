### Architecture

One command runs the pipeline end to end: `python -m src.build`.

```text
Qualtrics CSV          tickets / CRM / ERP
data/raw/qualtrics/    (generated, fixed seed)
        |                       |
        v                       v
   ingest_qualtrics / ingest_tickets
        |
   quality_flags → bias_check
        |
   baseline_rules + code_comments_llm
        |
   build_golden_set → evaluate
        |
   run_sql (DuckDB staging → marts → audit)
        |
   models (drivers, risk, segments)
        |
   insights → results/figures + results/exports
```

### Repo layout

```text
src/         build, insights, viz, evaluate, models, ingest, coding
sql/         staging, marts, audit checks
docs/        architecture, how to run, data dictionary, codebook
results/     figures (in git); exports (local)
data/        raw Qualtrics; synthetic CRM/ERP; golden set; processed (local)
site/        intercept pop-up demo
```

### What each step does

| Step | Module | Output |
| --- | --- | --- |
| Generate | `generate_synthetic.py` | accounts, orders, tickets |
| Ingest | `ingest_*.py` | tidy survey + tickets |
| Quality | `quality_flags.py` | flags; no deletes |
| Bias | `bias_check.py` | rating rates; survey vs CRM mix |
| Code | `baseline_rules.py`, `code_comments_llm.py` | themes + run log |
| Audit | `build_golden_set.py`, `evaluate.py` | kappa / F1 |
| SQL | `run_sql.py` + `sql/` | marts + audit tables |
| Models | `models.py` | drivers, risk, segments |
| Insights | `insights.py` | charts + CSV exports |
