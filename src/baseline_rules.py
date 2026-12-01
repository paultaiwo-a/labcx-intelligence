"""Keyword-rule baseline coder (no AI)."""

from __future__ import annotations

import re

import pandas as pd

from src.paths import PROCESSED

THEMES = [
    "Response time",
    "Communication",
    "Technical expertise",
    "Product or software defect",
    "Account, access and billing",
    "Website and information",
    "Ordering and delivery",
    "Other",
]

RULES: list[tuple[str, list[str]]] = [
    (
        "Response time",
        [
            r"\bwait",
            r"\bslow",
            r"\bdelay",
            r"\bdays?\b",
            r"\bhours?\b",
            r"\bsla\b",
            r"follow-?up",
            r"no update",
        ],
    ),
    (
        "Communication",
        [
            r"\bunclear\b",
            r"\btone\b",
            r"\bdismiss",
            r"callback",
            r"conflicting",
            r"no follow",
            r"status update",
        ],
    ),
    (
        "Technical expertise",
        [
            r"escalat",
            r"wrong answer",
            r"did not fix",
            r"unfamiliar",
            r"troubleshoot",
            r"knowledge",
            r"expertise",
        ],
    ),
    (
        "Product or software defect",
        [
            r"\bbug\b",
            r"\bcrash",
            r"error code",
            r"firmware",
            r"broken feature",
            r"defect",
            r"glitch",
        ],
    ),
    (
        "Account, access and billing",
        [
            r"password",
            r"login",
            r"permission",
            r"invoice",
            r"billing",
            r"refund",
            r"charg",
        ],
    ),
    (
        "Website and information",
        [
            r"website",
            r"documentation",
            r"\bdocs?\b",
            r"navigation",
            r"\bsearch\b",
            r"catalog",
            r"spec sheet",
            r"user accessible",
        ],
    ),
    (
        "Ordering and delivery",
        [
            r"backorder",
            r"shipment",
            r"deliver",
            r"\bquote\b",
            r"checkout",
            r"\bstock\b",
            r"\border\b",
            r"reordering",
        ],
    ),
]


def score_theme(text: str) -> tuple[str, str, bool]:
    lowered = text.lower()
    hits: list[tuple[str, str]] = []
    for theme, patterns in RULES:
        for pat in patterns:
            m = re.search(pat, lowered, flags=re.IGNORECASE)
            if m:
                # recover evidence from original casing where possible
                start, end = m.span()
                evidence = text[start:end] if end <= len(text) else m.group(0)
                hits.append((theme, evidence))
                break
    if not hits:
        return "Other", text[:40], True
    # first matching theme in codebook priority order
    theme, evidence = hits[0]
    return theme, evidence, False


def sentiment_heuristic(text: str) -> str:
    t = text.lower()
    neg = sum(w in t for w in ["not", "slow", "bad", "wrong", "broken", "cannot", "unclear", "dissatisf"])
    pos = sum(w in t for w in ["great", "good", "thank", "excellent", "helpful", "fast", "love"])
    if neg > pos:
        return "negative"
    if pos > neg:
        return "positive"
    return "neutral"


def code_frame(df: pd.DataFrame, text_col: str, id_col: str, source_type: str) -> pd.DataFrame:
    rows = []
    for _, row in df.iterrows():
        text = str(row[text_col] or "").strip()
        if not text:
            continue
        theme, evidence, ambiguous = score_theme(text)
        rows.append(
            {
                "source_id": row[id_col],
                "source_type": source_type,
                "text": text,
                "theme": theme,
                "sentiment": sentiment_heuristic(text),
                "ambiguous": ambiguous,
                "evidence": evidence,
                "reason": f"Keyword baseline matched theme={theme}",
                "coder": "baseline_rules_v1",
                "needs_review": ambiguous,
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    tickets = pd.read_csv(PROCESSED / "tickets_qc.csv")
    survey = pd.read_csv(PROCESSED / "survey_responses_weighted.csv")

    ticket_codes = code_frame(tickets, "subject", "ticket_id", "ticket")
    # Prefer primary survey comment; fall back to improve comment.
    survey = survey.copy()
    survey["text_for_coding"] = survey["comment"].fillna("").astype(str)
    empty = survey["text_for_coding"].str.strip() == ""
    survey.loc[empty, "text_for_coding"] = survey.loc[empty, "improve_comment"].fillna("").astype(str)
    survey_codes = code_frame(survey, "text_for_coding", "responseid", "survey")

    out = pd.concat([ticket_codes, survey_codes], ignore_index=True)
    path = PROCESSED / "text_codes_baseline.csv"
    out.to_csv(path, index=False)
    print(f"Wrote {len(out)} baseline codes -> {path}")


if __name__ == "__main__":
    main()
