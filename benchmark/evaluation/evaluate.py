import argparse
import json
from pathlib import Path

from benchmark.metrics.metrics import summarize


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize workflow benchmark results from JSON rows.")
    parser.add_argument("results", type=Path, help="JSON file containing a list of workflow metric rows")
    args = parser.parse_args()
    rows = json.loads(args.results.read_text(encoding="utf-8"))
    print(json.dumps(summarize(rows), indent=2))


if __name__ == "__main__":
    main()
