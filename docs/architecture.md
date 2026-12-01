### Architecture

One command runs the pipeline end to end: `python -m src.build`.

```text
Qualtrics CSV export (choice text)
data/raw/qualtrics/labcx_qualtrics_export.csv
        |
   ingest_qualtrics      tidy table, one row per response
        |
   quality_flags         partial, speeder, attention check, straight-lining
   bias_check            completed vs dropped-out responses
        |
   baseline_rules        keyword coder (no AI)
   code_comments_llm     model coder (offline by default, optional live API)
        |
   build_golden_set      sample for human labelling
   evaluate              model vs human, model vs baseline
        |
   run_sql               DuckDB staging -> marts -> audit checks
        |
   models                key driver analysis
        |
   insights              results/figures + results/exports
```

### Repo layout

```text
src/         pipeline steps (see table below)
sql/         DuckDB staging, marts, audit checks
docs/        architecture, how to run, data dictionary, codebook
prompts/     model coding prompt
results/     figures (in git); exports (local)
data/        raw Qualtrics export; golden set; processed (local)
site/        website intercept pop-up demo
```

### What each step does

| Step | Module | Output |
| --- | --- | --- |
| Ingest | `ingest_qualtrics.py` | `survey_responses.csv`, question dictionary |
| Quality | `quality_flags.py` | flags and `exclude_from_metrics`; no rows deleted |
| Bias | `bias_check.py` | completed vs dropped-out comparison |
| Code | `baseline_rules.py`, `code_comments_llm.py` | themes, sentiment, run log |
| Audit | `build_golden_set.py`, `evaluate.py` | golden set, kappa, theme count gaps |
| SQL | `run_sql.py` + `sql/` | facts, marts, audit tables |
| Model | `models.py` | key drivers of the recommend score |
| Charts | `insights.py`, `viz.py` | README figures and CSV exports |

### Quality rules

| Flag | Rule | Excluded from KPIs |
| --- | --- | --- |
| partial | Not finished or progress under 100% | Yes |
| speeder | Under a third of the median completion time (min 15s) | Yes |
| failed_attention_check | Did not pick "Satisfied" on the Q12 check item | Yes |
| straight_line_grid | Same answer for every Q12 area (6+ rated) | No, flagged only |
| repeated_text | Same text in two or more comment boxes | No, flagged only |
