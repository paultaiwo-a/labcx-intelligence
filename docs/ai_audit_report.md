# AI audit report

Trace → Test → Reconcile → Reproduce.

## Trace

- Every coded row is written to `data/processed/llm_codes.csv`.
- Every call (live or offline) is logged in `data/processed/llm_run_log.csv` with model name, prompt SHA-256, raw and parsed output, and timestamp.
- Each code carries an `evidence` span that must be an exact substring of the source text.

## Test

- Golden set: `data/golden/golden_set.csv` (stratified ticket themes + survey sample).
- Metrics: Cohen’s kappa for theme and sentiment; precision / recall / F1 by theme (`eval_theme_metrics.csv`).
- Pre-registered bar: theme kappa ≥ 0.70 (`eval_summary.csv`).
- Fairness check: kappa by comment-length band (`eval_fairness_by_length.csv`).

## Reconcile

- Survey raw = valid + flagged (`audit_survey_reconcile.csv`).
- Account-grain joins preserve account row counts (`audit_join_rowcounts.csv`).
- Value-range checks for CSAT/NPS and resolved-before-opened (`audit_value_ranges.csv`).

## Reproduce without AI

- `baseline_rules.py` codes the same corpus with keyword rules from `CODEBOOK.md`.
- Theme count gaps are listed in `eval_baseline_vs_llm_theme_counts.csv`.
- Headline driver direction should be checked against both coders before it is treated as model-dependent.

## Decision log

| Check | AI / pipeline result | Independent result | Decision |
| --- | --- | --- | --- |
| Theme coding | LLM theme labels | Golden-set kappa / F1 | Accept if kappa ≥ 0.70; otherwise correct prompt or codebook |
| KPI by channel | Low-CSAT by channel in marts | Recompute from `fact_ticket` | Accept if rates match within rounding |
| Causal claim (“email is worse because it is slower”) | Narrative from theme/channel cuts | Compare channel gap within response-time bands | Accept as association only unless the gap survives the control |
