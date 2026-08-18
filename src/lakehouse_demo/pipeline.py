"""Orchestrates generate -> bronze -> silver -> gold, writing parquet outputs."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .bronze import to_bronze
from .generator import generate_order_events
from .gold import to_gold_daily_customer_facts
from .silver import to_silver


def run(output_dir: str = "data/sample", n_orders: int = 200, seed: int = 42) -> dict[str, pd.DataFrame]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    events = generate_order_events(n_orders=n_orders, seed=seed)
    bronze = to_bronze(events)
    silver = to_silver(bronze)
    gold = to_gold_daily_customer_facts(silver)

    bronze.to_parquet(out / "bronze.parquet", index=False)
    silver.to_parquet(out / "silver.parquet", index=False)
    gold.to_parquet(out / "gold.parquet", index=False)

    return {"bronze": bronze, "silver": silver, "gold": gold}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the lakehouse medallion demo pipeline")
    parser.add_argument("--output-dir", default="data/sample")
    parser.add_argument("--n-orders", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    results = run(args.output_dir, args.n_orders, args.seed)
    for name, df in results.items():
        print(f"{name}: {len(df)} rows -> {args.output_dir}/")


if __name__ == "__main__":
    main()
