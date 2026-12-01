### Codebook: Vireo Lab Supply survey comments

Three open-text questions are coded, one primary theme per comment:

| Code | Question |
| --- | --- |
| `improve` | Q20 What's the main thing we could do better? |
| `nine_ten` | Q21 What would make it a 9 or 10? |
| `value` | Q22 What do you value most about us? |

Themes follow the eight service areas rated in Q12, plus software. Code the issue itself and ignore stock openers such as "Overall great." or "Generally good, but". If none fit, use **Other** and set `ambiguous = true`.

| Theme | Covers | Example |
| --- | --- | --- |
| Product quality and reliability | Consumable defects, instrument failures, batch consistency, data quality | "Vials from the last order had cracked caps." |
| Software and firmware | Crashes, bugs, firmware updates | "Firmware update broke our method files." |
| Technical support expertise | Escalations, wrong or scripted answers, fixes that did not work | "Had to escalate twice before reaching someone who understood the instrument." |
| Speed of response | Waiting for a reply, slow support, same-day answers | "Waited 9 days for a reply on a simple question." |
| Communication and updates | Vague emails, conflicting answers, status updates, being kept informed | "Different reps gave me different answers about the same order." |
| Ordering and delivery | Shipping, damage, backorders, late or wrong orders, quotes, reordering | "Shipment arrived damaged and the replacement was slow." |
| Pricing and value | Price rises, cost vs competitors, contract pricing, value for money | "Contract pricing isn't applied when I order online." |
| Website and documentation | Product pages, search, documentation links, application notes | "Product pages don't show stock or lead time." |
| Service and repair | Field engineers, repairs, calibration, service visits | "The engineer replaced the wrong part and had to come back." |
| Other | None of the above | |

Sentiment is positive, neutral or negative for the issue described, not the opener.

Prompt version: `prompts/code_comment_v2.txt`. Evidence must be an exact substring of the source text.

#### Human check

`data/golden/golden_set.csv` holds a stratified sample of coded comments (up to 6 per question and theme). Fill in `human_theme` and `human_sentiment` using this codebook without looking at the model's codes, then rerun the build. The evaluation step reports Cohen's kappa against these labels once at least 20 are filled in (bar: 0.70). Labels already entered are kept when the sample is rebuilt.
