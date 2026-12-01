.PHONY: all install generate ingest quality bias code sql models viz test clean

PYTHON ?= python3

all: generate ingest quality bias code sql models viz

install:
	$(PYTHON) -m pip install -r requirements.txt

generate:
	$(PYTHON) -m src.generate_synthetic

ingest:
	$(PYTHON) -m src.ingest_qualtrics
	$(PYTHON) -m src.ingest_tickets

quality:
	$(PYTHON) -m src.quality_flags

bias:
	$(PYTHON) -m src.bias_check

code:
	$(PYTHON) -m src.baseline_rules
	$(PYTHON) -m src.code_comments_llm
	$(PYTHON) -m src.build_golden_set
	$(PYTHON) -m src.evaluate

sql:
	$(PYTHON) -m src.run_sql

models:
	$(PYTHON) -m src.models

viz:
	$(PYTHON) -m src.dashboard

test:
	$(PYTHON) -m pytest tests/ -q

clean:
	rm -f data/processed/*.csv data/processed/*.parquet data/processed/*.duckdb dashboard/figures/*.png
