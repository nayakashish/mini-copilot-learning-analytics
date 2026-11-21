from copilot.complete import complete, split_partial, tokens_before


class Fake:
    """Always guesses the same words, whatever the code."""

    def __init__(self, guesses):
        self.guesses = guesses
        self.seen = None

    def predict_tokens(self, tokens, k=5):
        self.seen = tokens
        return self.guesses[:k]


def test_split_partial():
    assert split_partial("x = ret") == ("x = ", "ret")
    assert split_partial("x = ") == ("x = ", "")
    assert split_partial("foo(") == ("foo(", "")
    assert split_partial("total2") == ("", "total2")


def test_half_typed_word_is_taken_off_before_asking():
    f = Fake(["return", "range", "print"])
    complete(f, "def f():\n    ret")
    assert "ret" not in f.seen and f.seen[-1] == "<INDENT>"


def test_keeps_only_guesses_that_start_with_what_i_typed():
    out = complete(Fake(["print", "return", "range", "raise"]), "x = r")
    assert out["prefix"] == "r"
    assert out["suggestions"] == ["return", "range", "raise"]


def test_nothing_typed_keeps_everything():
    assert complete(Fake(["a", "b", "c"]), "x = ", k=2)["suggestions"] == ["a", "b"]


def test_nothing_matches_gives_nothing():
    assert complete(Fake(["print", "len"]), "x = zz")["suggestions"] == []


def test_placeholders_turn_into_text():
    out = complete(Fake(["<STR>", "<NUM>", "x"]), "x = ")
    assert out["suggestions"] == ['""', "0", "x"]


def test_layout_tokens_are_never_shown():
    out = complete(Fake(["<NEWLINE>", "<INDENT>", "<DEDENT>", "x"]), "x = 1")
    assert out["suggestions"] == ["x"]


def test_the_word_i_already_typed_is_not_suggested_again():
    assert complete(Fake(["for", "format"]), "x = for")["suggestions"] == ["format"]


def test_no_repeats():
    assert complete(Fake(["a", "a", "b"]), "x = ")["suggestions"] == ["a", "b"]


def test_indented_empty_line_gets_an_indent_token():
    assert tokens_before("def f():\n    ")[-1] == "<INDENT>"


def test_same_indent_gets_nothing_extra():
    assert tokens_before("def f():\n    x = 1\n    ")[-1] == "<NEWLINE>"


def test_going_back_out_gets_dedents():
    assert tokens_before("def f():\n    x = 1\n")[-1] == "<DEDENT>"
    assert tokens_before("class A:\n    def f(self):\n        x = 1\n    ").count("<DEDENT>") >= 1
