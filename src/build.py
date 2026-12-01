"""One-command rebuild: generate → ingest → quality → code → SQL → models → insights."""

from __future__ import annotations


def build() -> None:
    from src.baseline_rules import main as baseline
    from src.bias_check import main as bias
    from src.build_golden_set import main as golden
    from src.code_comments_llm import main as code_llm
    from src.evaluate import main as evaluate
    from src.generate_synthetic import main as generate
    from src.ingest_qualtrics import main as ingest_survey
    from src.ingest_tickets import main as ingest_tickets
    from src.insights import run_insights
    from src.models import main as models
    from src.quality_flags import main as quality
    from src.run_sql import main as run_sql

    print("1/8 generate synthetic CRM / ERP / tickets")
    generate()

    print("2/8 ingest Qualtrics + tickets")
    ingest_survey()
    ingest_tickets()

    print("3/8 quality flags + bias check")
    quality()
    bias()

    print("4/8 code text (baseline + LLM)")
    baseline()
    code_llm()

    print("5/8 golden set + evaluate")
    golden()
    evaluate()

    print("6/8 DuckDB marts")
    run_sql()

    print("7/8 models")
    models()

    print("8/8 insights")
    run_insights()
    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
