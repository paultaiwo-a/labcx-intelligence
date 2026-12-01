.PHONY: all build test

PYTHON ?= python3

all: build

build:
	$(PYTHON) -m src.build

test:
	$(PYTHON) -m pytest tests/ -q
