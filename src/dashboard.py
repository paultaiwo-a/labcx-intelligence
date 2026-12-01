"""Back-compat. Prefer insights charts via `python -m src.build`."""

from src.insights import run_insights


def main() -> None:
    run_insights()


if __name__ == "__main__":
    main()
