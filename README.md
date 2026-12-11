# Mini-Copilot (COSC 329 Learning Analytics project)

Next-token code suggestion for Python using letter n-grams, word n-grams
(n = 1..10) and an AST-based model. The models are evaluated with accuracy
and edit distance, and the best one is demoed in a small text editor.

The full write-up can be found here: [`report/final-report.pdf`](report/final-report.pdf).
This repo has the code, data list, results and notes that go into it.

## Status

Everything from the project spec is completed. 

| Spec item | Status | Where |
|---|---|---|
| 10+ Python projects, sources documented | done, 12 projects | `data/sources.csv` |
| 70% train / 30% test | done, 70.2% / 29.8% by tokens, split by project | `data/splits/`, `data/stats.csv` |
| Letter n-gram, n = 1..10, with smoothing | done | `src/copilot/ngram.py`, `predictors.py` |
| Word n-gram, n = 1..10, with smoothing | done | `src/copilot/ngram.py`, `predictors.py` |
| AST model with error-tolerant parsing | done | `src/copilot/repair.py`, `ast_model.py` |
| Accuracy and edit distance metrics | done | `src/copilot/metrics.py` |
| Results for each n and the AST model | done | `results/metrics/`, `results/figures/` |
| Pick the best model | done: ast-4, runner-up letter-10 | `report/model-comparison.md` |
| Best model in a text editor | done, Flask + CodeMirror | `editor/` |
| Swap in a second model and compare | done | `report/editor-experience.md`, `results/editor/stats.csv` |

Main results (4,000 test spots, real words only):

| model | top-1 | top-5 | normalized edit distance |
|---|---|---|---|
| ast-4 | 37.3% | 63.8% | 0.83 |
| word-4 | 35.4% | 59.6% | 0.88 |
| letter-10 | 31.9% | 56.2% | 0.77 |

### Known bugs and limits

- **Closing bracket loop**: with ast-4, after a `)` the top suggestion is
  often another `)`, so accepting the top one over and over gives `))))))`.
- **Tab can't indent**: Tab accepts the top suggestion while the list is open,
  so it can't be used to indent. Shift-Tab only does one level.
- **No proper un-indent**: going back a level means pressing backspace a few times.
- **Sometimes no suggestion at all**, for example right after `==`. I haven't
  found out exactly why yet.
- **The last word counts as half-typed until I press space**, so `with open`
  gives no `(` until there's a space after it.
- **No memory of the file**: names I just defined (like `totals`) don't get
  suggested unless they were common in the training data.
- **The editor stats can't be rebuilt from a clone**: the editor logs are
  gitignored (see [Editor](#the-editor)).

## Requirements

- Python 3.10
- git 2.27 or newer (for sparse checkout)
- Internet the first time the editor page loads (CodeMirror comes from a CDN)

Setup:

```sh
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Run every command from the repo root.

## Reproduce everything

In order:

```sh
python3 scripts/fetch_data.py         # download the 12 projects
python3 scripts/make_splits.py        # clean + 70/30 split
python3 scripts/train.py              # ~30 s
python3 scripts/evaluate.py           # all 20 n-gram models, ~5 min
python3 scripts/evaluate.py --model ast   # ~30 min
python3 scripts/plot.py
python3 scripts/compare.py
python3 -m pytest                     # the tests
python3 editor/app.py                 # the editor, http://127.0.0.1:5000
```

Each step is explained below.

## Dataset

I'm using 12 Python projects: some libraries, some apps, a games repo,
some teaching code, etc. They're all in [`data/sources.csv`](data/sources.csv)
with the repo URL, the commit I pinned, the license and what kind of project
it is. The `paths` column is for repos that are too big to use whole (CPython
and TheAlgorithms), so I only take some folders/files from them.

To download them into `data/raw/`:

```sh
python3 scripts/fetch_data.py                 # every project
python3 scripts/fetch_data.py flask sherlock  # only select few
```

It grabs each project at its pinned commit (with no history) and only checks out
the `.py` files. If a project is already downloaded it gets skipped, so it's
fine to run again and again.


### Cleaning and the split

```sh
python3 scripts/make_splits.py
```

I only keep the code that looks like what someone would actually be writing, so 
tests, docs, examples, `setup.py`, empty files, duplicates and files that
don't parse (on Python 3.10) get dropped. Then I cap every project at 80k
tokens (random files, fixed seed) so one big project like glances doesn't take
over the dataset and is more balanced with the other smaller projects from my list.

Since I chose to do the split by project, whole projects go to test until test is about 30%
of the tokens. This way the models get tested fully on code it has never seen. With the seed
329 and my list, that's 8 projects in train and 4 in test (flask, python-patterns, sherlock,
thealgorithms), 70.2% / 29.8% of the tokens. You could use `--unit file` to split by file
instead.

The file lists end up in `data/splits/train.txt` and `data/splits/test.txt`,
and the numbers per project in `data/stats.csv`.

## Models

```sh
python3 scripts/train.py
```

This file trains the word and letter n-gram models on the train split and pickles
them into `models/` (takes about 30 seconds). Each pickle has the
counts for every n from 1 to 10, so that's all 20 models at once.

- **Word tokens** come from Python's `tokenize`. Comments are dropped, strings
  and numbers become `<STR>` and `<NUM>`, and newlines/indents are kept as
  `<NEWLINE>`, `<INDENT>`, `<DEDENT>`.
- **The letter model** reads the same tokens written out as text with a space
  between each one, and it predicts the next word by spelling it out letter
  by letter until it writes a space.
- **Smoothing** is backoff + add-k. If context was never seen in training,
  the model drops the oldest token and tries again and again down until no context at all.
  At the level it lands on, every count gets k = 0.1 added so nothing ever has
  probability 0. Words seen fewer than 2 times in training become `<UNK>`.

Every model has the same `predict(code, k)` method that gives k suggestions,
so the evaluation and the editor can swap them around as needed.

### The AST model

The AST model builds off the word-4 model. Word-4 gives its 20 best
guesses, and AST checks each one. It checks by adding the predicted word and seeing if the 
python code will still parse afterwards.
The words that still parse get rewarded and place higher in the suggestion box.

The important thing here is that code at most cut points are almost never valid (open bracket,
half a string, an `if x:` with nothing under it), and `ast.parse` just errors
on all of that. So `src/copilot/repair.py` fixes the ending first, then we use
parso's tokenizer to see what's still open, then try to close it, and add a `pass` or a dummy value where something is missing so it parses.
Then `ast.parse` gives a yes or no. If the code can't be fixed at all,
the AST model just uses word-4's order.

## Evaluation

```sh
python3 scripts/evaluate.py
```

For each of the 4 test projects I pick 1,000 random spots (seed 329). At each spot the model sees the code before it and
guesses the next word. The main score only uses spots where the next word is a real word, and newline/indent tokens are taken out of the guesses since the editor doesn't suggest them. A second score includes them, just because I wanted to see how it would do with them as well.

Results go to `results/metrics/ngram.csv` and `results/metrics/ngram_by_project.csv`, which is split by project. The full thing took about 5 minutes for my Mac.

The AST model then gets the same spots, run next to word-4 since that's the one I found with best performance:

```sh
python3 scripts/evaluate.py --model ast
python3 scripts/ast_examples.py
```

Results go to `results/metrics/ast.csv` and `ast_by_project.csv`. This one was much slower for me (about 30 minutes) because almost every guess gets repaired and parsed.


## Charts

```sh
python3 scripts/plot.py
```

Makes the charts in `results/figures/`: accuracy vs n, edit distance vs n, and
accuracy vs n for each test project. If `results/metrics/ast.csv` exists, the
AST model shows up as a star at n = 4.

## Comparing the models

```sh
python3 scripts/compare.py
```

Puts the AST model, word-4, the best word n and the best letter n side by side
in `results/metrics/comparison.csv`. It needs both evaluations
run first. My notes on why ast-4 is the best and letter-10 the runner-up are in
[`report/model-comparison.md`](report/model-comparison.md).

## The editor

Needs the models from `scripts/train.py` first.

```sh
python3 editor/app.py                  # ast-4, the best model
python3 editor/app.py --model letter   # letter-10, the runner-up
python3 editor/app.py --model word     # word-4
```

Then open http://127.0.0.1:5000. `--n` picks a different n and `--port` a different port.

It's a small Flask server with a CodeMirror page. When I stop typing for a moment the
page sends the code to the server and shows up to 5 suggestions under the cursor.
Tab accepts the top one, Up/Down move through the list and Esc closes it. The top bar
shows which model is running and how long the last answer took.

If I'm in the middle of a word (like `ret`), `src/copilot/complete.py` takes the
half-typed part off, asks the model for 30 guesses and keeps the ones that start
with what I typed.

Every event (suggestion shown, accepted, dismissed, time taken) is logged to
`editor/logs/<time>-<model>.jsonl`. To turn the logs into numbers:

```sh
python3 scripts/editor_stats.py editor/logs/<ast run>.jsonl editor/logs/<letter run>.jsonl
```

That writes `results/editor/stats.csv`. The logs are gitignored, so the stats can't be
rebuilt from a fresh clone. The two runs I used were `20261128-121635-ast-4.jsonl` and
`20261128-123835-letter-10.jsonl`.

The task I typed with both models is [`report/average_columns.py`](report/average_columns.py),
my notes from both runs are in [`report/editor-experience.md`](report/editor-experience.md)
and screenshots are in `results/screenshots/`.

### Hosting it for someone else (temporary)

So the TA or instructor can try the editor without installing anything, I run it in docker
on my server and put a Cloudflare tunnel in front of it. The image only has the ast-4 model
(trained with `--max-n 4`, which gives the same suggestions as n = 10 for ast-4), so it uses
about 130 MB of memory, and it doesn't log anything.

```sh
docker compose --profile tunnel up -d --build   # needs internet to fetch the data and train
docker compose logs tunnel                      # the https://<random>.trycloudflare.com link is in here
```

`docker-compose.yml` restarts it if it stops, and caps it at 0.5 CPU and 256 MB. The link is made by a `cloudflared` container, and anyone with it can use the editor.
The link only works while the tunnel is running. To take it down: `docker compose --profile tunnel down`.

## Tests

```sh
python3 -m pytest
```

There are 100 tests, with one test file per module in `src/copilot/` plus the editor. All of them pass.
What each one checks, and how the models themselves were tested, is in [`TESTING.md`](TESTING.md).

## What the files do

```
data/
  sources.csv        the 12 projects: URL, pinned commit, license, paths
  splits/            train.txt and test.txt, the file lists
  stats.csv          tokens per project and what got dropped
  raw/               (gitignored) the fetched projects
src/copilot/         all the logic, each one has a test file in tests/
scripts/             short entry points, run from the repo root
editor/              the Flask + CodeMirror editor
tests/               pytest, one file per module
results/
  metrics/           csvs from the evaluation
  figures/           charts for the report
  editor/            stats.csv from the editor logs
  screenshots/       the editor with each model
report/              the report PDF, my notes for it and the editor task file
models/              (gitignored) the trained pickles
```

`src/copilot/`, grouped by what part of the project it's for:
- Dataset: `dataset.py` (cleaning and the split by project)
- Letter and word n-grams: `tokenizers.py` (code to word tokens and to letters),
  `ngram.py` (the n-gram model with backoff and add-k), `predictors.py`
  (word and letter predictors, save/load, `get_predictor`)
- AST model: `repair.py` (closes open brackets and strings in cut-off code),
  `ast_model.py` (word-4 guesses reordered by whether the code parses)
- Metrics and evaluation: `metrics.py` (accuracy and edit distance),
  `evaluate.py` (picks the cut points and scores a model on them),
  `compare.py` (builds the comparison table from the csvs)
- Editor: `complete.py` (suggestions for a half-typed word),
  `editor_stats.py` (numbers from the editor logs)

`scripts/`:
- `fetch_data.py`, `make_splits.py`, `train.py`, `evaluate.py`: the pipeline, in that order
- `ast_examples.py`: where the AST model helps or hurts vs word-4
- `plot.py`: the charts
- `compare.py`: the comparison table
- `editor_stats.py`: the editor log numbers

`editor/`:
- `app.py`: the Flask server, loads one model and answers the page
- `static/`: `index.html`, `editor.js`, `editor.css`, the CodeMirror page

`report/`:
- `final-report.pdf`: the report
- `model-comparison.md`: which model is best and why
- `editor-experience.md`: notes from using ast-4 and letter-10, stats, what's missing
- `average_columns.py`: the script I typed in the editor with each model
