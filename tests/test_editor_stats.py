from copilot.editor_stats import read_events, stats


def event(kind, model="ast-4", **extra):
    return {"event": kind, "model": model, **extra}


def test_counts_for_one_model():
    row, = stats([
        event("shown", ms=2),
        event("shown", ms=10),
        event("none", ms=4),
        event("accepted", word="return", prefix="ret", rank=1),
        event("dismissed"),
    ])
    assert (row["asked"], row["shown"], row["no_suggestion"]) == (3, 2, 1)
    assert row["accepted"] == 1 and row["accept_rate"] == 0.5
    assert row["rank_2"] == 1 and row["rank_1"] == 0
    assert row["keystrokes_saved"] == 3 and row["median_ms"] == 4


def test_one_row_per_model():
    rows = stats([event("shown", ms=1), event("shown", model="letter-10", ms=1)])
    assert [r["model"] for r in rows] == ["ast-4", "letter-10"]


def test_nothing_shown_does_not_divide_by_zero():
    row, = stats([event("none", ms=5)])
    assert row["accept_rate"] == 0 and row["no_suggestion"] == 1


def test_read_events_joins_files_and_skips_blank_lines(tmp_path):
    a, b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    a.write_text('{"event": "shown"}\n\n')
    b.write_text('{"event": "none"}\n')
    assert [e["event"] for e in read_events([a, b])] == ["shown", "none"]
