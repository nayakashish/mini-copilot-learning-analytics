"""Numbers from the editor logs, one row per model.

I name the log files so that only the real task runs get counted. Run from the
repo root:
    python3 scripts/editor_stats.py editor/logs/<ast run>.jsonl editor/logs/<letter run>.jsonl
Writes results/editor/stats.csv and prints it.
"""

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, "src")
from copilot.editor_stats import COLUMNS, read_events, stats  # noqa: E402

OUT = Path("results/editor/stats.csv")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("logs", nargs="+", type=Path)
    args = parser.parse_args()

    rows = stats(read_events(args.logs))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(OUT.read_text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
