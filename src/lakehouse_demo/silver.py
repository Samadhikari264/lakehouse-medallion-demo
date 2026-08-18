"""Silver layer: schema validation and 'latest event wins' dedup per order.

Cancellation/refund events take precedence over created/updated events even
when timestamps tie, since a cancellation is a stronger, terminal signal
about order state.
"""
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = ["order_id", "customer_id", "sku", "quantity", "unit_price", "order_ts", "event_type"]

_EVENT_PRECEDENCE = {"created": 0, "updated": 1, "cancelled": 2, "refunded": 2}


class SchemaValidationError(ValueError):
    pass


def to_silver(bronze_df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLUMNS if c not in bronze_df.columns]
    if missing:
        raise SchemaValidationError(f"bronze layer missing required columns: {missing}")

    df = bronze_df.copy()
    df["order_ts"] = pd.to_datetime(df["order_ts"], utc=True)
    df["_precedence"] = df["event_type"].map(_EVENT_PRECEDENCE).fillna(0)

    df = df.sort_values(["order_id", "order_ts", "_precedence"])
    latest = df.groupby("order_id", as_index=False).tail(1).drop(columns=["_precedence"])

    latest["line_total"] = latest["quantity"] * latest["unit_price"]
    return latest.sort_values("order_ts").reset_index(drop=True)
