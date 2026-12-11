import sys

sys.path.insert(0, "editor")
from app import create_app  # noqa: E402


class Fake:
    name = "fake-1"

    def predict_tokens(self, tokens, k=5):
        return ["return", "range"]


def test_predict_endpoint():
    client = create_app(Fake()).test_client()
    out = client.post("/predict", json={"code": "x = r", "k": 5}).get_json()
    assert out["suggestions"] == ["return", "range"]
    assert out["prefix"] == "r" and out["model"] == "fake-1" and out["ms"] >= 0


def test_page_and_model_name():
    client = create_app(Fake()).test_client()
    assert b"editor.js" in client.get("/").data
    assert client.get("/model").get_json() == {"name": "fake-1"}


def test_log_writes_a_line(tmp_path):
    log = tmp_path / "log.jsonl"
    client = create_app(Fake(), log).test_client()
    assert client.post("/log", json={"event": "accepted", "word": "return"}).status_code == 204
    assert '"event": "accepted"' in log.read_text()


def test_password_blocks_without_login():
    client = create_app(Fake(), password="secret").test_client()
    assert client.get("/").status_code == 401
    assert client.post("/predict", json={"code": "x = r"}).status_code == 401


def test_password_lets_the_right_one_in():
    import base64
    ok = {"Authorization": "Basic " + base64.b64encode(b"ta:secret").decode()}
    bad = {"Authorization": "Basic " + base64.b64encode(b"ta:wrong").decode()}
    client = create_app(Fake(), password="secret").test_client()
    assert client.get("/", headers=ok).status_code == 200
    assert client.get("/", headers=bad).status_code == 401

