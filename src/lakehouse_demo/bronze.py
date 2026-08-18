"""Bronze layer: append-only raw landing with ingestion audit columns."""
from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from .generator import OrderEvent


def to_bronze(events: list[OrderEvent]) -> pd.DataFrame:
    df = pd.DataFrame([e.__dict__ for e in events])
    df["_ingested_at"] = datetime.now(timezone.utc).isoformat()
    df["_source_system"] = "retail-orders-sim"
    return df
