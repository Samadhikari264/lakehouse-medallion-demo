import pytest

pyspark = pytest.importorskip("pyspark")
pytest.importorskip("delta")

from pyspark.sql import functions as F  # noqa: E402

from delta_pipeline import bronze_to_silver, build_spark, silver_to_gold  # noqa: E402


@pytest.fixture(scope="module")
def spark():
    session = build_spark()
    yield session
    session.stop()


def test_bronze_to_silver_latest_event_wins(spark):
    rows = [
        {"order_id": "o1", "customer_id": "c1", "quantity": 2, "unit_price": 10.0,
         "order_ts": "2026-01-01T00:00:00", "event_type": "created"},
        {"order_id": "o1", "customer_id": "c1", "quantity": 5, "unit_price": 10.0,
         "order_ts": "2026-01-01T01:00:00", "event_type": "updated"},
    ]
    bronze_df = spark.createDataFrame(rows).withColumn("order_ts", F.to_timestamp("order_ts"))
    silver_df = bronze_to_silver(bronze_df)

    assert silver_df.count() == 1
    row = silver_df.collect()[0]
    assert row["quantity"] == 5
    assert row["line_total"] == 50.0


def test_bronze_to_silver_cancellation_wins_tiebreak(spark):
    rows = [
        {"order_id": "o1", "customer_id": "c1", "quantity": 2, "unit_price": 10.0,
         "order_ts": "2026-01-01T00:00:00", "event_type": "updated"},
        {"order_id": "o1", "customer_id": "c1", "quantity": 0, "unit_price": 10.0,
         "order_ts": "2026-01-01T00:00:00", "event_type": "cancelled"},
    ]
    bronze_df = spark.createDataFrame(rows).withColumn("order_ts", F.to_timestamp("order_ts"))
    silver_df = bronze_to_silver(bronze_df)

    assert silver_df.count() == 1
    assert silver_df.collect()[0]["event_type"] == "cancelled"


def test_silver_to_gold_aggregates(spark):
    rows = [
        {"order_id": "o1", "customer_id": "c1", "order_ts": "2026-01-01T00:00:00", "line_total": 30.0, "event_type": "created"},
        {"order_id": "o2", "customer_id": "c1", "order_ts": "2026-01-01T05:00:00", "line_total": 20.0, "event_type": "cancelled"},
    ]
    silver_df = spark.createDataFrame(rows).withColumn("order_ts", F.to_timestamp("order_ts"))
    gold_df = silver_to_gold(silver_df)
    row = gold_df.filter(gold_df.customer_id == "c1").collect()[0]
    assert row["total_spend"] == 50.0
    assert row["order_count"] == 2
    assert row["cancelled_count"] == 1
