"""Load the Qualtrics export into a tidy table, one row per response."""

from __future__ import annotations

import pandas as pd

from src.paths import RAW_FILE

# Answer text -> score
SAT_SCORES = {
    "Extremely dissatisfied": 1, "Very dissatisfied": 1,
    "Somewhat dissatisfied": 2, "Dissatisfied": 2,
    "Neither satisfied nor dissatisfied": 3,
    "Somewhat satisfied": 4, "Satisfied": 4,
    "Extremely satisfied": 5, "Very satisfied": 5,
}
LIKELY_SCORES = {
    "Extremely unlikely": 1, "Somewhat unlikely": 2, "Neither likely nor unlikely": 3,
    "Somewhat likely": 4, "Extremely likely": 5,
}
EASE_SCORES = {
    "Extremely difficult": 1, "Somewhat difficult": 2, "Neither easy nor difficult": 3,
    "Somewhat easy": 4, "Extremely easy": 5,
}

# Q12 grid: "How satisfied are you with each of the following?"
AREAS = {
    "Q12_1": "Product quality and reliability",
    "Q12_2": "Technical support expertise",
    "Q12_3": "Speed of response",
    "Q12_4": "Communication and updates",
    "Q12_5": "Ordering and delivery",
    "Q12_6": "Pricing and value",
    "Q12_7": "Website and documentation",
    "Q12_8": "Service and repair",
}

# Numeric-code exports: decode only the rating scales. Each one was checked
# against the 0-10 recommend score (it rises or falls steadily with it), and the
# Q12 attention item confirms 4 = Satisfied. Category questions (organization,
# role, region, channel...) cannot be decoded from codes alone and are skipped.
_SAT5 = ["Extremely dissatisfied", "Somewhat dissatisfied", "Neither satisfied nor dissatisfied",
         "Somewhat satisfied", "Extremely satisfied"]
_GRID = ["Very dissatisfied", "Dissatisfied", "Neither satisfied nor dissatisfied", "Satisfied",
         "Very satisfied", "Not applicable"]
CODE_LABELS = {
    "Q9": _SAT5,
    "Q10": list(LIKELY_SCORES),
    "Q11": ["Definitely not", "Probably not", "Might or might not", "Probably yes", "Definitely yes"],
    "Q16": list(EASE_SCORES),
    **{f"Q12_{i}": _GRID for i in range(1, 10)},
}


def load_export(path=RAW_FILE) -> pd.DataFrame:
    """Read a Qualtrics CSV (row 1 = question IDs, rows 2-3 = labels and import IDs)."""
    df = pd.read_csv(path, skiprows=[1, 2], dtype=str)
    if df["Q9"].dropna().str.fullmatch(r"\d+").all():  # numeric-code export
        for col, labels in CODE_LABELS.items():
            codes = pd.to_numeric(df[col], errors="coerce")
            df[col] = codes.map(lambda c: labels[int(c) - 1] if pd.notna(c) else None)
    return df


def tidy(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame()
    # Some exports leave ResponseId blank; fall back to the row number.
    out["response_id"] = df["ResponseId"].fillna(pd.Series([f"row_{i + 1:05d}" for i in range(len(df))]))
    out["finished"] = df["Finished"].str.lower().isin(["true", "1"])
    out["duration_seconds"] = pd.to_numeric(df["Duration (in seconds)"], errors="coerce")
    out["nps"] = pd.to_numeric(df["Q8_1"], errors="coerce")
    out["csat"] = df["Q9"].map(SAT_SCORES)
    out["buy_again"] = df["Q10"].map(LIKELY_SCORES)
    out["considering_others"] = df["Q11"]
    for col, area in AREAS.items():
        out[area] = df[col].map(SAT_SCORES)  # "Not applicable" becomes blank
    out["attention_check"] = df["Q12_9"]
    out["ease"] = df["Q16"].map(EASE_SCORES)
    out["improve_comment"] = df["Q20"]
    out["nine_ten_comment"] = df["Q21"]
    out["value_comment"] = df["Q22"]
    return out


def load_survey() -> pd.DataFrame:
    return tidy(load_export())
