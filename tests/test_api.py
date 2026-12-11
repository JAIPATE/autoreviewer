VALID = {"name": "Widget", "quantity": 5, "price": 9.99}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_get_item(client):
    created = client.post("/items", json=VALID)
    assert created.status_code == 201
    body = created.json()
    assert body["id"] == 1 and body["name"] == "Widget"
    assert client.get(f"/items/{body['id']}").json() == body


def test_list_items_and_pagination(client):
    for i in range(3):
        client.post("/items", json={**VALID, "name": f"Item {i}"})
    assert len(client.get("/items").json()) == 3
    assert len(client.get("/items?limit=2").json()) == 2
    assert len(client.get("/items?skip=2").json()) == 1


def test_update_item(client):
    item_id = client.post("/items", json=VALID).json()["id"]
    resp = client.put(f"/items/{item_id}", json={"name": "Gadget", "quantity": 1, "price": 2.5})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Gadget"


def test_delete_item(client):
    item_id = client.post("/items", json=VALID).json()["id"]
    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404


def test_missing_item_returns_404(client):
    assert client.get("/items/999").status_code == 404
    assert client.put("/items/999", json=VALID).status_code == 404
    assert client.delete("/items/999").status_code == 404


def test_blank_name_rejected(client):
    assert client.post("/items", json={**VALID, "name": "   "}).status_code == 422


def test_negative_quantity_rejected(client):
    assert client.post("/items", json={**VALID, "quantity": -1}).status_code == 422


def test_non_positive_price_rejected(client):
    assert client.post("/items", json={**VALID, "price": 0}).status_code == 422


def test_name_is_trimmed(client):
    resp = client.post("/items", json={**VALID, "name": "  Bolt  "})
    assert resp.json()["name"] == "Bolt"


def test_invalid_pagination_rejected(client):
    assert client.get("/items?limit=0").status_code == 422
    assert client.get("/items?skip=-1").status_code == 422


def test_dashboard_and_static_assets_served(client):
    home = client.get("/")
    assert home.status_code == 200
    assert "Inventory Manager" in home.text
    assert client.get("/static/styles.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200


def test_update_validation_errors(client):
    item_id = client.post("/items", json=VALID).json()["id"]
    assert client.put(f"/items/{item_id}", json={**VALID, "name": "   "}).status_code == 422
    assert client.put(f"/items/{item_id}", json={**VALID, "quantity": -5}).status_code == 422
    assert client.put(f"/items/{item_id}", json={**VALID, "price": -1.0}).status_code == 422


def test_boundary_values(client):
    zero_qty = client.post("/items", json={"name": "A" * 100, "quantity": 0, "price": 0.01})
    assert zero_qty.status_code == 201
    assert zero_qty.json()["quantity"] == 0
    too_long = client.post("/items", json={"name": "A" * 101, "quantity": 1, "price": 1.0})
    assert too_long.status_code == 422


def test_get_db_yields_and_closes_session():
    from app.database import get_db

    gen = get_db()
    session = next(gen)
    assert session is not None
    gen.close()
