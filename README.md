# Data Engineering Pipeline

A restartable Python ETL starter that extracts product records from MySQL, validates and normalizes them, then writes deterministic CSV snapshots.

## Pipeline
`Extract → Validate → Transform → Load → Report`

- Streaming-friendly extraction interface and explicit batch boundaries.
- Required-field, type and duplicate-key checks with row-level error reporting.
- Idempotent output: a run replaces its output atomically.
- Structured logging and non-zero exit on invalid records.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python -m pipeline --input data/products.csv --output output/products.csv
```

The included CSV source makes the project runnable without a database. For MySQL, install the `mysql` extra and configure the connection variables. Do not store credentials in source control.

## Quality checks
```bash
pytest
ruff check .
ruff format --check .
```

## Production extensions
- [ ] MySQL CDC / incremental watermark extraction
- [ ] Object storage sink (S3-compatible) and partitioned Parquet
- [ ] Orchestration with Airflow or Dagster
- [ ] Great Expectations / Soda data contracts
- [ ] Metrics for freshness, volume, rejects and duration

## Reliability
The pipeline writes to a temporary file in the destination directory and uses an atomic rename after successful validation. Invalid rows are sent to a rejects file so the successful dataset is never partially published.
