# Findings memo — Vireo Lab Supply CX

Audience: CX manager. Numbers are produced by `make all` from the committed raw and synthetic inputs.

## Finding 1 — Response time bands track low satisfaction

Tickets answered after longer first-response bands show higher low-CSAT rates than fast bands.  
**Recommendation:** Protect urgent and high-priority queues with a tighter first-response target and publish the banded rate on the weekly scorecard.

## Finding 2 — Rating coverage is incomplete

A large share of tickets are never rated. Channel and priority mix differ between rated and unrated work, so raw ticket CSAT can look healthier than the full book of business.  
**Recommendation:** Report rating rate beside CSAT, and treat unrated volume as a coverage KPI—not silent satisfaction.

## Finding 3 — Website and information themes show up in both survey comments and ticket subjects

Coded open text surfaces website/documentation and response-time language as recurring themes. The keyword baseline and LLM coder agree on the broad ranking even when individual labels differ.  
**Recommendation:** Pair a website content fix (search/docs) with the response-time operating rhythm so survey VoC and ticket VoC move together.

## Limitations

- Most Qualtrics rows in the current export are test responses; treat survey cuts as method demonstration and rely on tickets for volume statistics.
- CRM and ERP tables are simulated (fixed seed).
- Text coding in the default run uses a deterministic offline coder so the repo reproduces without an API key; a live model can be enabled via `.env`.
- Associations are not proven causal; controlled comparisons belong in the AI audit decision log.
