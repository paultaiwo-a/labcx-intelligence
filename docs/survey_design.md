# Survey design — Vireo Lab Supply

Short website / CX feedback survey fielded in Qualtrics for this project.

## Core measures

- **NPS** (0–10 recommend)
- **Overall CSAT** (5-point satisfaction)
- **CES** (ease of getting what was needed)
- Channel used, resolution status, open-text improvement / praise

## Embedded / join keys

Responses are joined to simulated CRM accounts via `account_id`. When Qualtrics embedded data is absent in an export, ingest assigns a stable hash-based account id from `ResponseId` so the join model still runs.

## Sampling note

The companion `site/` pop-up demo shows intercept-style rules: delay, partial traffic sample, once per session. Production website feedback would be configured with Digital and IT teams on the live site.
