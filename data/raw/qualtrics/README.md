# Qualtrics raw export

- `labcx_qualtrics_export.csv`: Vireo Lab Supply customer survey, 2,000 responses.
- Format: three header rows (question IDs, question labels, ImportIds), then response rows.
- This file is a numeric-code export. The pipeline decodes rating scales whose direction is verified against the recommend score and leaves category questions blank (see `src/ingest_qualtrics.py`). A choice-text export works too and fills in every question.
- ResponseId is blank in this export, so responses are keyed by row number. ExternalReference holds the customer account.
- No names, emails or IP addresses are present or used.
