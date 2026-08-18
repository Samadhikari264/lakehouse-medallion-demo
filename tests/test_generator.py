from lakehouse_demo.generator import generate_order_events


def test_generate_order_events_deterministic_with_seed():
    a = generate_order_events(n_orders=10, seed=7)
    b = generate_order_events(n_orders=10, seed=7)
    assert [e.order_id for e in a] == [e.order_id for e in b]


def test_revision_rate_zero_means_one_event_per_order():
    events = generate_order_events(n_orders=20, seed=1, revision_rate=0.0)
    assert len(events) == 20
    assert all(e.event_type == "created" for e in events)


def test_revision_rate_one_means_two_events_per_order():
    events = generate_order_events(n_orders=20, seed=1, revision_rate=1.0)
    assert len(events) == 40
