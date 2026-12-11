# Editor with the ast-4 model only, small enough to leave running.
# Build stage: fetch the 12 projects and train. Needs internet.
FROM python:3.10-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY data/sources.csv data/sources.csv
COPY data/splits data/splits
COPY scripts scripts
COPY src src
RUN python scripts/fetch_data.py
# ast-4 only uses n up to 4, so n = 1..4 is the same answers with ~1/8 of the memory
RUN python scripts/train.py --max-n 4

FROM python:3.10-slim
WORKDIR /app
RUN pip install --no-cache-dir Flask==3.1.0 parso==0.8.7
COPY src src
COPY editor editor
COPY --from=build /app/models/word.pkl models/word.pkl
EXPOSE 5000
CMD ["python", "editor/app.py", "--model", "ast", "--host", "0.0.0.0", "--no-log"]
