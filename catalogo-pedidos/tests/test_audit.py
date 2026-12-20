from app.services import orders


def test_new_order_is_audited(client, monkeypatch):
    events = []
    monkeypatch.setattr(orders, "notify_order", lambda *event: events.append(event))
    item = client.post("/items", json={"name": "Caneca", "price_cents": 2500}).json()
    order = client.post("/orders", json={"item_id": item["id"], "qty": 1}).json()
    assert events == [(order["id"], "paid")]
