#!/usr/bin/env python3
"""Back-compat entry point. Prefer: python -m src.build"""

from src.build import build

if __name__ == "__main__":
    raise SystemExit(build())
