"""The editor: a Flask server with a CodeMirror page that shows suggestions as I type.

Run from the repo root (needs the models from scripts/train.py):
    python3 editor/app.py                  # ast-4, the best model
    python3 editor/app.py --model letter   # letter-10, the runner-up
    python3 editor/app.py --model word     # word-4
then open http://127.0.0.1:5000
"""

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

sys.path.insert(0, "src")
from copilot.complete import complete  # noqa: E402
from copilot.predictors import get_predictor  # noqa: E402

HERE = Path(__file__).parent
LOGS = HERE / "logs"
DEFAULT_N = {"ast": 4, "word": 4, "letter": 10}


MAX_CODE = 20_000  # chars, so a hosted copy can't be fed huge files


def create_app(predictor, log_file: Path | None = None) -> Flask:
    app = Flask(__name__, static_folder=str(HERE / "static"), static_url_path="/static")
    app.config["MAX_CONTENT_LENGTH"] = 100_000

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/model")
    def model():
        return jsonify(name=predictor.name)

    @app.post("/predict")
    def predict():
        body = request.get_json(force=True)
        start = time.perf_counter()
        out = complete(predictor, body.get("code", "")[-MAX_CODE:], int(body.get("k", 5)))
        out["ms"] = round((time.perf_counter() - start) * 1000)
        out["model"] = predictor.name
        return jsonify(out)

    @app.post("/log")
    def log():
        if log_file is not None:
            event = {"time": datetime.now().isoformat(timespec="milliseconds"),
                     "model": predictor.name, **request.get_json(force=True)}
            with log_file.open("a") as f:
                f.write(json.dumps(event) + "\n")
        return "", 204

    return app


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", choices=sorted(DEFAULT_N), default="ast")
    parser.add_argument("--n", type=int, help="n for the model (default: 4 for word and ast, 10 for letter)")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--host", default="127.0.0.1", help="0.0.0.0 inside docker")
    parser.add_argument("--no-log", action="store_true", help="don't write the event log (for hosting)")
    args = parser.parse_args()

    n = args.n or DEFAULT_N[args.model]
    print(f"loading {args.model} model (n={n})...")
    predictor = get_predictor(args.model, n)

    log_file = None
    if not args.no_log:
        LOGS.mkdir(exist_ok=True)
        log_file = LOGS / f"{datetime.now():%Y%m%d-%H%M%S}-{predictor.name}.jsonl"
    print(f"{predictor.name} ready, {'not logging' if log_file is None else f'logging to {log_file}'}")
    create_app(predictor, log_file).run(host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
