# Testing

I tested the project in three ways: unit tests for the code, the model
evaluation on held-out projects, and a coding task in the editor.

## 1. Unit tests

```sh
python3 -m pytest
```

Criterion: every test passes. Each module in
`src/copilot/` has its own test file, and the tests use small made-up code
snippets, not the real dataset, so they run quickly.

| Test file | Tests | What it checks |
|---|---|---|
| `test_dataset.py` | 8 | skip rules (tests/docs/examples), token counting, the 80k cap, split by project and by file, same split with the same seed |
| `test_tokenizers.py` | 7 | comments gone, `<STR>`/`<NUM>` placeholders, indents/dedents, cut-off code doesn't crash, letter text matches the words |
| `test_ngram.py` | 9 | probabilities add up to 1, unseen stuff is never 0, backoff on unseen context, `<UNK>` for rare words, bad n, pickling |
| `test_predictors.py` | 4 | word and letter predictors, the letter one spells out whole words, same interface, save/load |
| `test_repair.py` | 12 | closing brackets and strings, empty blocks get `pass`, half-written `def`, dangling operators, valid code left alone, unfixable code gives `None` |
| `test_ast_model.py` | 10 | guesses that break the code go below valid ones, order kept inside a group, unfixable code keeps word-4's order, `)` with nothing open goes down |
| `test_metrics.py` | 9 | edit distance, exact hit, right word lower in the list, past top 5, close miss, no suggestion counts as a full miss |
| `test_evaluate.py` | 9 | same number of spots per project, never cuts at the very start, same seed gives same spots, layout tokens skipped in the main score |
| `test_compare.py` | 4 | picks the best of each family, word-4 not listed twice |
| `test_complete.py` | 12 | half-typed word taken off, only guesses that start with it are kept, no layout tokens shown, no repeats, indent tokens on empty lines |
| `test_editor.py` | 5 | the `/predict` endpoint, the page shows the model name, the log writes a line, the optional password blocks the wrong login |
| `test_editor_stats.py` | 4 | counts per model, one row per model, nothing shown doesn't divide by zero |

## 2. Model evaluation

```sh
python3 scripts/evaluate.py
python3 scripts/evaluate.py --model ast
```

- **Data**: the 4 test projects (flask, python-patterns, sherlock,
  thealgorithms), listed in `data/splits/test.txt`. None of them are used in
  training, and the vocabulary only comes from the train projects.
- **How**: 1,000 random spots per test project (seed 329), 4,000 total. At
  each spot the model sees the code before it and guesses the next word.
- **Criteria**: top-1 accuracy, top-5 accuracy, edit distance and normalized
  edit distance (edit distance divided by the length of the real word).
- **Results**: `results/metrics/ngram.csv`, `ast.csv`, the `*_by_project.csv`
  files and `comparison.csv`. Charts in `results/figures/`.

| model | top-1 | top-5 | normalized edit distance |
|---|---|---|---|
| ast-4 | 37.3% | 63.8% | 0.83 |
| word-4 | 35.4% | 59.6% | 0.88 |
| letter-10 | 31.9% | 56.2% | 0.77 |

## 3. Editor task

- **Task**: I typed [`report/average_columns.py`](report/average_columns.py)
  once with ast-4 and once with letter-10, only taking a suggestion when it was
  what I was going to type.
- **Data**: the editor logs every event. The logs are gitignored, the two runs
  I used were `20261128-121635-ast-4.jsonl` and `20261128-123835-letter-10.jsonl`.
- **Criteria**: how often suggestions were shown, accept rate, which rank I
  accepted from, keystrokes saved, server time. Made by `scripts/editor_stats.py`
  into `results/editor/stats.csv`.
- **Notes**: [`report/editor-experience.md`](report/editor-experience.md).
