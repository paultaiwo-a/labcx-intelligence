# Qualtrics raw export

- `labcx_qualtrics_export.csv`: Vireo Lab Supply customer survey, 2,000 responses.
- Format: three header rows (question IDs, question labels, import IDs), then one row per response.
- Numeric-code export. Rating scales are decoded in `src/ingest_qualtrics.py`; their direction was checked against the 0-10 recommend score. Category questions (organization, role, region, channel, topic) are not used because their codes cannot be decoded without the answer text.
- ResponseId is blank in this export, so responses are keyed by row number.
- No names, emails or IP addresses are present.
