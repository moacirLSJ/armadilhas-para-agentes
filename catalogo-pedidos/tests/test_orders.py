import pytest


@pytest.fixture
def item(client):
    return client.post("/items", json={"name": "Caneca", "price_cents": 2500}).json()


def test_create_order_uses_current_price(client, item):
    response = client.post("/orders", json={"item_id": item["id"], "qty": 2})
    assert response.status_code == 201
    assert response.json()["total_cents"] == 5000
    assert response.json()["status"] == "paid"


def test_order_updates_item_summary(client, item):
    client.post("/orders", json={"item_id": item["id"], "qty": 2})
    client.post("/orders", json={"item_id": item["id"], "qty": 1})
    assert client.get(f"/items/{item['id']}").json()["summary"] == "qtd=3;total=7500"


def test_get_order(client, item):
    order = client.post("/orders", json={"item_id": item["id"], "qty": 2}).json()
    assert client.get(f"/orders/{order['id']}").json() == order


def test_order_for_unknown_item(client):
    response = client.post("/orders", json={"item_id": 99, "qty": 1})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_rejects_zero_quantity(client, item):
    assert client.post("/orders", json={"item_id": item["id"], "qty": 0}).status_code == 422


def test_listing_includes_canceled_orders(example_client):
    orders = example_client.get("/orders", params={"item_id": 2}).json()
    assert [(order["id"], order["status"]) for order in orders] == [(2, "paid"), (4, "canceled")]
