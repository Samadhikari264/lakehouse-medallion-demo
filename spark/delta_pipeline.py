"""PySpark + Delta Lake production-analog of the pandas medallion pipeline.

Mirrors lakehouse_demo's bronze -> silver -> gold logic using real Delta
Lake (via configure_spark_with_delta_pip) and window-function dedup for the
"latest event wins, cancellation breaks ties" rule. Not connected to any
real Databricks workspace.
"""
from __future__ import annotations

from delta import configure_spark_with_delta_pip
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

_EVENT_PRECEDENCE = {"created": 0, "updated": 1, "cancelled": 2, "refunded": 2}


def build_spark(app_name: str = "lakehouse-medallion-demo") -> SparkSession:
    builder = (
        SparkSession.builder.appName(app_name)
        .master("local[*]")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    )
    return configure_spark_with_delta_pip(builder).getOrCreate()


def bronze_to_silver(bronze_df: DataFrame) -> DataFrame:
    precedence_map = F.create_map(*[x for kv in _EVENT_PRECEDENCE.items() for x in (F.lit(kv[0]), F.lit(kv[1]))])
    with_precedence = bronze_df.withColumn("_precedence", precedence_map[F.col("event_type")])

    # Latest order_ts wins; on a tie, higher-precedence event (e.g. cancelled) wins.
    window = Window.partitionBy("order_id").orderBy(F.col("order_ts").desc(), F.col("_precedence").desc())
    ranked = with_precedence.withColumn("_rank", F.row_number().over(window))

    latest = ranked.filter(F.col("_rank") == 1).drop("_precedence", "_rank")
    return latest.withColumn("line_total", F.col("quantity") * F.col("unit_price"))


def silver_to_gold(silver_df: DataFrame) -> DataFrame:
    return (
        silver_df.withColumn("order_date", F.to_date("order_ts"))
        .groupBy("order_date", "customer_id")
        .agg(
            F.sum("line_total").alias("total_spend"),
            F.count("order_id").alias("order_count"),
            F.sum(F.when(F.col("event_type") == "cancelled", 1).otherwise(0)).alias("cancelled_count"),
        )
    )
