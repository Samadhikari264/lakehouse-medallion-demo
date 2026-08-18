"""Synthetic retail order-event generator.

All data is fabricated for demo purposes and is not derived from any
production system. Events can arrive out of order and be superseded by
later updates/cancellations - that's intentional, it's what the Silver
layer's dedup logic is built to handle.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

SKUS = [f"SKU-{i:04d}" for i in range(1, 31)]
EVENT_TYPES = ["created", "updated", "cancelled", "refunded"]
LOYALTY_TIERS = ["none", "silver", "gold", "platinum"]


def _hex_id(rng: random.Random, n_bytes: int) -> str:
    return rng.getrandbits(n_bytes * 8).to_bytes(n_bytes, "big").hex()


@dataclass
class OrderEvent:
    order_id: str
    customer_id: str
    sku: str
    quantity: int
    unit_price: float
    order_ts: str
    loyalty_tier: str
    event_type: str


def generate_order_events(n_orders: int = 100, seed: int | None = 42, revision_rate: float = 0.3) -> list[OrderEvent]:
    """Generate order events. Some orders get 2-3 revision events (updated/
    cancelled/refunded) after their initial `created` event, controlled by
    `revision_rate`, so Silver-layer "latest event wins" logic has real
    superseding events to resolve."""
    rng = random.Random(seed)
    now = datetime.now(timezone.utc)
    events: list[OrderEvent] = []

    for _ in range(n_orders):
        order_id = _hex_id(rng, 8)
        customer_id = _hex_id(rng, 4)
        sku = rng.choice(SKUS)
        quantity = rng.randint(1, 5)
        unit_price = round(rng.uniform(5, 300), 2)
        loyalty_tier = rng.choices(LOYALTY_TIERS, weights=[55, 25, 15, 5])[0]
        created_ts = now - timedelta(hours=rng.randint(0, 240))

        events.append(
            OrderEvent(
                order_id=order_id,
                customer_id=customer_id,
                sku=sku,
                quantity=quantity,
                unit_price=unit_price,
                order_ts=created_ts.isoformat(),
                loyalty_tier=loyalty_tier,
                event_type="created",
            )
        )

        if rng.random() < revision_rate:
            revision_type = rng.choice(["updated", "cancelled", "refunded"])
            revision_ts = created_ts + timedelta(hours=rng.randint(1, 48))
            events.append(
                OrderEvent(
                    order_id=order_id,
                    customer_id=customer_id,
                    sku=sku,
                    quantity=quantity if revision_type == "updated" else 0,
                    unit_price=unit_price,
                    order_ts=revision_ts.isoformat(),
                    loyalty_tier=loyalty_tier,
                    event_type=revision_type,
                )
            )

    return events
