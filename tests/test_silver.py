import pandas as pd
import pytest

from lakehouse_demo.generator import OrderEvent
from lakehouse_demo.silver import SchemaValidationError, to_silver


def _bronze_df(events: list[OrderEvent]) -> pd.DataFrame:
    df = pd.DataFrame([e.__dict__ for e in events])
    df["_ingested_at"] = "2026-01-01T00:00:00Z"
    df["_source_system"] = "test"
    return df


def test_latest_event_wins_on_update():
    events = [
        OrderEvent("o1", "c1", "SKU-0001", 2, 10.0, "2026-01-01T00:00:00Z", "gold", "created"),
        OrderEvent("o1", "c1", "SKU-0001", 5, 10.0, "2026-01-01T01:00:00Z", "gold", "updated"),
    ]
    silver = to_silver(_bronze_df(events))
    assert len(silver) == 1
    assert silver.iloc[0]["quantity"] == 5
    assert silver.iloc[0]["event_type"] == "updated"


def test_cancellation_wins_precedence_at_same_timestamp():
    events = [
        OrderEvent("o1", "c1", "SKU-0001", 2, 10.0, "2026-01-01T00:00:00Z", "gold", "updated"),
        OrderEvent("o1", "c1", "SKU-0001", 0, 10.0, "2026-01-01T00:00:00Z", "gold", "cancelled"),
    ]
    silver = to_silver(_bronze_df(events))
    assert len(silver) == 1
    assert silver.iloc[0]["event_type"] == "cancelled"


def test_missing_columns_raises():
    with pytest.raises(SchemaValidationError):
        to_silver(pd.DataFrame({"order_id": ["a"]}))


def test_line_total_computed():
    events = [OrderEvent("o1", "c1", "SKU-0001", 3, 10.0, "2026-01-01T00:00:00Z", "gold", "created")]
    silver = to_silver(_bronze_df(events))
    assert silver.iloc[0]["line_total"] == 30.0
