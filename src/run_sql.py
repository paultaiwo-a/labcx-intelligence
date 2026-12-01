"""Execute DuckDB SQL models and export mart CSVs."""

from __future__ import annotations

from pathlib import Path

import duckdb

from src.paths import DUCKDB_PATH, PROCESSED, ROOT, SQL_DIR


def run_sql_file(con: duckdb.DuckDBPyConnection, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    con.execute(sql)


def export_table(con: duckdb.DuckDBPyConnection, table: str, out: Path) -> None:
    con.execute(f"COPY {table} TO '{out.as_posix()}' (HEADER, DELIMITER ',')")


def main() -> None:
    if DUCKDB_PATH.exists():
        DUCKDB_PATH.unlink()

    con = duckdb.connect(str(DUCKDB_PATH))
    con.execute(f"PRAGMA file_search_path='{ROOT.as_posix()}'")

    for name in ["01_staging.sql", "02_marts.sql", "03_audit_checks.sql"]:
        path = SQL_DIR / name
        print(f"Running {path.name} ...")
        run_sql_file(con, path)

    exports = [
        "dim_account",
        "fact_ticket",
        "fact_survey_response",
        "fact_order",
        "fact_text_code",
        "mart_account_ops",
        "mart_cx_kpis",
        "mart_ticket_drivers",
        "mart_survey_by_segment",
        "mart_ai_audit",
        "audit_survey_reconcile",
        "audit_join_rowcounts",
        "audit_value_ranges",
    ]
    for table in exports:
        export_table(con, table, PROCESSED / f"{table}.csv")
        print(f"  exported {table}")

    con.close()
    print(f"DuckDB database -> {DUCKDB_PATH}")


if __name__ == "__main__":
    main()
