"""Gold layer: daily customer-level fact aggregation for BI/reporting."""
from __future__ import annotations

import pandas as pd


def to_gold_daily_customer_facts(silver_df: pd.DataFrame) -> pd.DataFrame:
    df = silver_df.copy()
    df["order_date"] = df["order_ts"].dt.date

    grouped = df.groupby(["order_date", "customer_id"], as_index=False).agg(
        total_spend=("line_total", "sum"),
        order_count=("order_id", "count"),
        cancelled_count=("event_type", lambda s: (s == "cancelled").sum()),
        avg_loyalty_tier=("loyalty_tier", lambda s: s.mode().iat[0] if not s.mode().empty else None),
    )
    return grouped.sort_values(["order_date", "customer_id"]).reset_index(drop=True)
