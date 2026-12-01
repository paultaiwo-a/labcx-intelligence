"""Allow `python -m src` as an alias for build."""

from src.build import build

if __name__ == "__main__":
    build()
