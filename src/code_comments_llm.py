"""LLM-style comment coder with optional live API; default is deterministic offline coder."""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from src.baseline_rules import RULES, sentiment_heuristic
from src.paths import PROCESSED, PROMPTS, ROOT

load_dotenv(ROOT / ".env")


def prompt_sha() -> str:
    text = (PROMPTS / "code_comment_v1.txt").read_text(encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def offline_llm_code(text: str) -> dict:
    """Deterministic stand-in for an LLM so the repo runs without an API key.

    Slightly richer than pure baseline: scores all theme hits and picks the best,
    and requires evidence to be an exact substring.
    """
    lowered = text.lower()
    scores: dict[str, tuple[int, str]] = {}
    for theme, patterns in RULES:
        score = 0
        evidence = ""
        for pat in patterns:
            matches = list(re.finditer(pat, lowered, flags=re.IGNORECASE))
            if matches:
                score += len(matches)
                m = matches[0]
                evidence = text[m.start() : m.end()]
        if score:
            scores[theme] = (score, evidence)

    if not scores:
        theme, evidence, ambiguous = "Other", text[: min(40, len(text))], True
    else:
        theme = max(scores.items(), key=lambda kv: kv[1][0])[0]
        evidence = scores[theme][1]
        ambiguous = False

    if evidence and evidence not in text:
        return {
            "theme": theme,
            "sentiment": sentiment_heuristic(text),
            "ambiguous": True,
            "evidence": "",
            "reason": "Evidence failed substring check",
            "needs_review": True,
        }

    return {
        "theme": theme,
        "sentiment": sentiment_heuristic(text),
        "ambiguous": ambiguous,
        "evidence": evidence,
        "reason": f"Offline LLM coder selected {theme}",
        "needs_review": ambiguous,
    }


def live_llm_code(text: str) -> dict | None:
    """Optional OpenAI call when USE_LIVE_LLM=true and OPENAI_API_KEY is set."""
    if os.getenv("USE_LIVE_LLM", "false").lower() not in {"1", "true", "yes"}:
        return None
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI  # optional dependency
    except ImportError:
        return None

    client = OpenAI(api_key=api_key)
    template = (PROMPTS / "code_comment_v1.txt").read_text(encoding="utf-8")
    prompt = template.replace("{{TEXT}}", text)
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    resp = client.chat.completions.create(
        model=model,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    raw = resp.choices[0].message.content or "{}"
    parsed = json.loads(raw)
    evidence = str(parsed.get("evidence") or "")
    needs_review = evidence not in text
    if needs_review:
        # one retry already conceptually consumed; mark for review
        parsed["needs_review"] = True
        parsed["ambiguous"] = True
    else:
        parsed["needs_review"] = bool(parsed.get("ambiguous", False))
    parsed["_raw"] = raw
    parsed["_model"] = model
    return parsed


def code_texts(df: pd.DataFrame, text_col: str, id_col: str, source_type: str, run_id: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    codes = []
    logs = []
    psha = prompt_sha()
    for _, row in df.iterrows():
        text = str(row[text_col] or "").strip()
        if not text:
            continue
        live = live_llm_code(text)
        if live is None:
            parsed = offline_llm_code(text)
            model = "offline_llm_v1"
            raw = json.dumps(parsed)
        else:
            parsed = live
            model = parsed.pop("_model", os.getenv("LLM_MODEL", "gpt-4o-mini"))
            raw = parsed.pop("_raw", json.dumps(parsed))

        codes.append(
            {
                "source_id": row[id_col],
                "source_type": source_type,
                "text": text,
                "theme": parsed.get("theme", "Other"),
                "sentiment": parsed.get("sentiment", "neutral"),
                "ambiguous": bool(parsed.get("ambiguous", False)),
                "evidence": parsed.get("evidence", ""),
                "reason": parsed.get("reason", ""),
                "coder": "llm_v1",
                "needs_review": bool(parsed.get("needs_review", False)),
            }
        )
        logs.append(
            {
                "run_id": run_id,
                "source_id": row[id_col],
                "source_type": source_type,
                "model": model,
                "prompt_sha256": psha,
                "raw_output": raw,
                "parsed_output": json.dumps({k: parsed.get(k) for k in ["theme", "sentiment", "ambiguous", "evidence", "reason", "needs_review"]}),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )
    return pd.DataFrame(codes), pd.DataFrame(logs)


def main() -> None:
    run_id = datetime.now(timezone.utc).strftime("run_%Y%m%dT%H%M%SZ")
    tickets = pd.read_csv(PROCESSED / "tickets_qc.csv")
    # Sample for coding volume similar to the project design.
    ticket_sample = tickets.sample(n=min(500, len(tickets)), random_state=42)

    survey = pd.read_csv(PROCESSED / "survey_responses_weighted.csv").copy()
    survey["text_for_coding"] = survey["comment"].fillna("").astype(str)
    empty = survey["text_for_coding"].str.strip() == ""
    survey.loc[empty, "text_for_coding"] = survey.loc[empty, "improve_comment"].fillna("").astype(str)

    t_codes, t_logs = code_texts(ticket_sample, "subject", "ticket_id", "ticket", run_id)
    s_codes, s_logs = code_texts(survey, "text_for_coding", "responseid", "survey", run_id)

    codes = pd.concat([t_codes, s_codes], ignore_index=True)
    logs = pd.concat([t_logs, s_logs], ignore_index=True)

    # Prefer LLM codes as the primary coded table used by SQL marts.
    codes.to_csv(PROCESSED / "text_codes.csv", index=False)
    codes.to_csv(PROCESSED / "llm_codes.csv", index=False)
    logs.to_csv(PROCESSED / "llm_run_log.csv", index=False)
    print(f"Wrote {len(codes)} LLM codes and {len(logs)} log rows (run_id={run_id})")


if __name__ == "__main__":
    main()
