import pandas as pd

from lakehouse_demo.gold import to_gold_daily_customer_facts


def test_gold_aggregation_correctness():
    silver = pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3"],
            "customer_id": ["c1", "c1", "c2"],
            "order_ts": pd.to_datetime(
                ["2026-01-01T00:00:00Z", "2026-01-01T05:00:00Z", "2026-01-01T00:00:00Z"], utc=True
            ),
            "line_total": [30.0, 20.0, 50.0],
            "event_type": ["created", "cancelled", "created"],
            "loyalty_tier": ["gold", "gold", "silver"],
        }
    )
    gold = to_gold_daily_customer_facts(silver)

    c1_row = gold[gold["customer_id"] == "c1"].iloc[0]
    assert c1_row["total_spend"] == 50.0
    assert c1_row["order_count"] == 2
    assert c1_row["cancelled_count"] == 1

    c2_row = gold[gold["customer_id"] == "c2"].iloc[0]
    assert c2_row["total_spend"] == 50.0
    assert c2_row["cancelled_count"] == 0
