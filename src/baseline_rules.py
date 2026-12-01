"""Keyword-rule baseline coder (no AI)."""

from __future__ import annotations

import re

import pandas as pd

from src.paths import PROCESSED

THEMES = [
    "Product quality and reliability",
    "Software and firmware",
    "Technical support expertise",
    "Speed of response",
    "Communication and updates",
    "Ordering and delivery",
    "Pricing and value",
    "Website and documentation",
    "Service and repair",
    "Other",
]

# Order matters for the baseline coder: the first theme with a hit wins.
RULES: list[tuple[str, list[str]]] = [
    (
        "Service and repair",
        [r"\bengineer\b", r"wrong part", r"\bvisit\b", r"\brepair", r"calibration", r"service case"],
    ),
    (
        "Speed of response",
        [
            r"\bslower\b",
            r"far too long",
            r"get back to me",
            r"over a week",
            r"same day",
            r"quick response",
            r"response times?",
            r"nobody responded",
            r"\bwait",
            r"\bchase",
        ],
    ),
    (
        "Technical support expertise",
        [
            r"escalate twice",
            r"understood the instrument",
            r"\bscript\b",
            r"couldn't answer",
            r"method question",
            r"suggested fix",
            r"application scientist",
            r"integration issue",
            r"knew our method",
        ],
    ),
    (
        "Software and firmware",
        [r"firmware", r"\bsoftware\b", r"\bcrash", r"\bbug\b"],
    ),
    (
        "Product quality and reliability",
        [
            r"cracked",
            r"retention times?",
            r"detector",
            r"\bbatch\b",
            r"consumables, batch",
            r"\breliable\b",
            r"data quality",
            r"\bdefect",
        ],
    ),
    (
        "Pricing and value",
        [r"\bprices?\b", r"\bpricing\b", r"expensive", r"\bvalue\b", r"\bcost"],
    ),
    (
        "Website and documentation",
        [r"website", r"\bsite\b", r"product pages?", r"documentation", r"application notes", r"\bsearch\b", r"certificate of analysis"],
    ),
    (
        "Communication and updates",
        [
            r"never told",
            r"\bvague\b",
            r"different answers",
            r"\bupdates?\b",
            r"keeps me informed",
            r"followed up",
            r"\bstatus\b",
        ],
    ),
    (
        "Ordering and delivery",
        [
            r"\bship",
            r"backorder",
            r"\bdeliver",
            r"arrived",
            r"\bquote\b",
            r"catalog number",
            r"reorder",
            r"\borders?\b",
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


NEGATIVE_CUES = [
    "not ", "n't", "never", "nobody", "no ", "slow", "wait", "late", "too long", "too expensive",
    "wrong", "broke", "crash", "cracked", "fail", "damaged", "vague", "inconsistent", "hard to",
    "discontinued", "escalate", "chase", "went up", "different answers", "needs to improve", "please fix",
]
POSITIVE_CUES = [
    "great", "good", "thank", "excellent", "helpful", "love", "reliable", "consistent", "easy",
    "useful", "happy", "quick", "clear", "arrive on time", "really knew", "solved", "same day", "informed",
    "keep it up",
]
# Stock openers that carry no opinion about the issue that follows.
_OPENERS = ("overall great.", "happy customer.", "honestly,", "main issue:", "to be honest,")


def sentiment_heuristic(text: str) -> str:
    t = text.lower().strip()
    for opener in _OPENERS:
        if t.startswith(opener):
            t = t[len(opener):].strip()
    # "Generally good, but X": the part after "but" is what the comment is about.
    if " but " in t:
        t = t.split(" but ", 1)[1]
    t = t.replace("otherwise it's fine", "").replace("inconsistent", "inconsistent ")
    neg = sum(cue in t for cue in NEGATIVE_CUES)
    pos = sum(cue in t for cue in POSITIVE_CUES if not (cue == "consistent" and "inconsistent" in t))
    if neg > pos:
        return "negative"
    if pos > neg:
        return "positive"
    return "neutral"


def code_frame(df: pd.DataFrame, text_col: str, id_col: str, source_type: str) -> pd.DataFrame:
    rows = []
    for _, row in df.iterrows():
        text = "" if pd.isna(row[text_col]) else str(row[text_col]).strip()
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


# Open-text questions that get coded, keyed by the source_type used downstream.
TEXT_SOURCES = {
    "improve": "improve_comment",  # Q20 What's the main thing we could do better?
    "nine_ten": "nine_ten_comment",  # Q21 What would make it a 9 or 10?
    "value": "value_comment",  # Q22 What do you value most about us?
}


def main() -> None:
    survey = pd.read_csv(PROCESSED / "survey_responses_qc.csv")
    parts = [code_frame(survey, col, "responseid", src) for src, col in TEXT_SOURCES.items()]
    out = pd.concat(parts, ignore_index=True)
    path = PROCESSED / "text_codes_baseline.csv"
    out.to_csv(path, index=False)
    print(f"Wrote {len(out)} baseline codes -> {path}")


if __name__ == "__main__":
    main()
