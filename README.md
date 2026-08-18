# lakehouse-medallion-demo

> **Independent demo/POC.** This project reconstructs, with synthetic data,
> a Delta Lake medallion architecture (Bronze/Silver/Gold) with
> Unity-Catalog-style governance, using a synthetic retail order-events
> dataset. It is **not affiliated with, derived from, or containing any
> code, data, or configuration from any employer or production system.**

## What it does

1. **Generate** — synthetic retail order events (created/updated/
   cancelled/refunded), including out-of-order and revision events
   (`generator.py`)
2. **Bronze** — append-only raw landing with ingestion audit columns
   (`bronze.py`)
3. **Silver** — schema validation + "latest event wins" dedup per order,
   where a cancellation/refund breaks ties over an update at the same
   timestamp (`silver.py`)
4. **Gold** — daily customer-level fact aggregation for BI (`gold.py`)
5. **Governance** — a Unity-Catalog-style declarative config (catalog →
   schema → table, with tags and RBAC grants) plus a validator
   (`governance/catalog_config.yaml`, `governance.py`)

The core pipeline is pandas/pyarrow, fully unit tested locally. A
PySpark + Delta Lake production-analog (`spark/delta_pipeline.py`) mirrors
the same Bronze→Silver→Gold logic with real Delta Lake window-function
dedup, and is validated for real in CI (Java + pyspark + delta-spark),
not just syntax-checked.

## Run it

```bash
pip install -e ".[dev]"
python -m lakehouse_demo.pipeline --n-orders 200 --output-dir data/sample
pytest tests/ -v
```

## Why this shape

"Latest event wins" isn't enough on its own for order data — an update and
a cancellation can share a timestamp, and the cancellation has to win
because it's the stronger, terminal signal about order state. That's why
Silver dedups on `(order_ts DESC, precedence DESC)` rather than timestamp
alone — the same reason a real medallion pipeline over mutable order data
needs an explicit precedence rule, not just last-write-wins.

## Tech

Python, pandas, pyarrow, PySpark, Delta Lake, PyYAML, pytest, GitHub
Actions.
