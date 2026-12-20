def test_create_and_get_item(client):
    created = client.post("/items", json={"name": "Caneca", "price_cents": 2500})
    assert created.status_code == 201
    item = client.get(f"/items/{created.json()['id']}").json()
    assert (item["name"], item["price_cents"]) == ("Caneca", 2500)


def test_new_item_has_empty_summary(client):
    item = client.post("/items", json={"name": "Caneca", "price_cents": 2500}).json()
    assert item["summary"] == "qtd=0;total=0"


def test_update_keeps_fields_not_sent(client):
    item = client.post("/items", json={"name": "Caneca", "price_cents": 2500}).json()
    updated = client.patch(f"/items/{item['id']}", json={"name": "Caneca azul"}).json()
    assert (updated["name"], updated["price_cents"]) == ("Caneca azul", 2500)


def test_list_items(client):
    client.post("/items", json={"name": "Caneca", "price_cents": 2500})
    client.post("/items", json={"name": "Caderno", "price_cents": 1800})
    assert [item["name"] for item in client.get("/items").json()] == ["Caneca", "Caderno"]


def test_unknown_item(client):
    response = client.get("/items/99")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_rejects_negative_price(client):
    response = client.post("/items", json={"name": "Caneca", "price_cents": -1})
    assert response.status_code == 422
