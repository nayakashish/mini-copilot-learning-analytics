"""Suggestions for an editor, where I'm often in the middle of a word.

The models guess the whole next word after a finished word. In the editor I
might have typed `ret` and want `return`. So if the code ends in a half-typed
word I take it off, ask the model for the next words, and keep the ones that
start with what I typed.
"""

import re

from copilot.evaluate import LAYOUT
from copilot.tokenizers import DEDENT, INDENT, NEWLINE, word_tokens

PARTIAL = re.compile(r"[A-Za-z_][A-Za-z0-9_]*$")
POOL = 30  # how many guesses to ask the model for before filtering
INSERT = {"<STR>": '""', "<NUM>": "0"}  # what a placeholder token turns into in the editor


def split_partial(code: str) -> tuple[str, str]:
    """(code before the half-typed word, the half-typed word or '')"""
    m = PARTIAL.search(code)
    return (code[:m.start()], m.group()) if m else (code, "")


def tokens_before(before: str) -> list[str]:
    """Word tokens for the code before the cursor.

    tokenize only writes <INDENT>/<DEDENT> when a real word shows up on the
    line, but while I'm typing the line is still empty (just spaces). The models
    were trained with the layout token there, so I add it from how far I'm indented.
    """
    tokens = word_tokens(before)
    lines = before.split("\n")
    here = lines[-1]
    if tokens and tokens[-1] == NEWLINE and not here.strip():
        earlier = [l for l in lines[:-1] if l.strip()]
        before_indent = len(earlier[-1]) - len(earlier[-1].lstrip()) if earlier else 0
        diff = len(here) - before_indent
        if diff > 0:
            tokens.append(INDENT)
        elif diff < 0:
            tokens += [DEDENT] * max(1, -diff // 4)
    return tokens


def complete(predictor, code: str, k: int = 5, pool: int = POOL) -> dict:
    """The top k suggestions for the end of `code`, and the half-typed word they replace."""
    before, prefix = split_partial(code)
    guesses = predictor.predict_tokens(tokens_before(before), pool + len(LAYOUT))

    out = []
    for g in guesses:
        if g in LAYOUT:
            continue  # the editor never suggests a newline or an indent
        word = INSERT.get(g, g)
        if word.startswith(prefix) and word != prefix and word not in out:
            out.append(word)
    return {"prefix": prefix, "suggestions": out[:k]}
