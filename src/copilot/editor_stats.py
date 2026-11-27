"""Turns the editor's event logs into one row of numbers per model."""

import json
from pathlib import Path
from statistics import median

COLUMNS = ["model", "asked", "shown", "no_suggestion", "accepted", "accept_rate",
           "rank_1", "rank_2", "rank_3", "rank_4", "rank_5", "keystrokes_saved", "median_ms"]


def read_events(paths: list[Path]) -> list[dict]:
    return [json.loads(line) for p in paths for line in p.read_text().splitlines() if line.strip()]


def model_stats(model: str, events: list[dict]) -> dict:
    """accept_rate is accepted / times a list was shown.

    keystrokes_saved is the letters of each accepted word minus what I had
    already typed (the Tab press isn't taken off).
    """
    shown = [e for e in events if e["event"] == "shown"]
    none = [e for e in events if e["event"] == "none"]
    accepted = [e for e in events if e["event"] == "accepted"]
    times = [e["ms"] for e in shown + none]
    row = {
        "model": model,
        "asked": len(shown) + len(none),
        "shown": len(shown),
        "no_suggestion": len(none),
        "accepted": len(accepted),
        "accept_rate": round(len(accepted) / len(shown), 3) if shown else 0,
        "keystrokes_saved": sum(len(e["word"]) - len(e["prefix"]) for e in accepted),
        "median_ms": median(times) if times else "",
    }
    for rank in range(5):  # the log counts ranks from 0
        row[f"rank_{rank + 1}"] = sum(e["rank"] == rank for e in accepted)
    return row


def stats(events: list[dict]) -> list[dict]:
    models = sorted({e["model"] for e in events})
    return [model_stats(m, [e for e in events if e["model"] == m]) for m in models]
