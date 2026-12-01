"""Code open-text comments into themes with keyword rules (see docs/codebook.md)."""

from __future__ import annotations

import re

import pandas as pd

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

# Order matters: the first theme with a keyword hit wins.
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


def code_theme(text: str) -> str:
    lowered = text.lower()
    for theme, patterns in RULES:
        if any(re.search(p, lowered) for p in patterns):
            return theme
    return "Other"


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


def code_sentiment(text: str) -> str:
    t = text.lower().strip()
    for opener in _OPENERS:
        if t.startswith(opener):
            t = t[len(opener):].strip()
    # "Generally good, but X": the part after "but" is what the comment is about.
    if " but " in t:
        t = t.split(" but ", 1)[1]
    t = t.replace("otherwise it's fine", "")
    neg = sum(cue in t for cue in NEGATIVE_CUES)
    pos = sum(cue in t for cue in POSITIVE_CUES if not (cue == "consistent" and "inconsistent" in t))
    if neg > pos:
        return "negative"
    if pos > neg:
        return "positive"
    return "neutral"


# Open-text questions that get coded
QUESTIONS = {
    "improve_comment": "improve",  # Q20 What's the main thing we could do better?
    "nine_ten_comment": "improve",  # Q21 What would make it a 9 or 10?
    "value_comment": "value",  # Q22 What do you value most about us?
}


def code_comments(survey: pd.DataFrame) -> pd.DataFrame:
    """One row per non-empty comment, with its theme and sentiment."""
    rows = []
    for col, group in QUESTIONS.items():
        for rid, text in survey[["response_id", col]].dropna().itertuples(index=False):
            text = str(text).strip()
            if text:
                rows.append(
                    {
                        "response_id": rid,
                        "question": col,
                        "group": group,
                        "text": text,
                        "theme": code_theme(text),
                        "sentiment": code_sentiment(text),
                    }
                )
    return pd.DataFrame(rows)
