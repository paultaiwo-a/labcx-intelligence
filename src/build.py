"""One-command rebuild: ingest → quality → code text → SQL marts → drivers → charts."""

from __future__ import annotations


def build() -> int:
    from src.baseline_rules import main as baseline
    from src.bias_check import main as bias
    from src.build_golden_set import main as golden
    from src.code_comments_llm import main as code_llm
    from src.evaluate import main as evaluate
    from src.ingest_qualtrics import main as ingest_survey
    from src.insights import run_insights
    from src.models import main as models
    from src.quality_flags import main as quality
    from src.run_sql import main as run_sql

    print("1/7 ingest Qualtrics export")
    ingest_survey()

    print("2/7 quality flags + non-response check")
    quality()
    bias()

    print("3/7 code open text (baseline + model)")
    baseline()
    code_llm()

    print("4/7 golden set + evaluate")
    golden()
    evaluate()

    print("5/7 DuckDB marts")
    run_sql()

    print("6/7 key driver model")
    models()

    print("7/7 charts")
    run_insights()
    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
