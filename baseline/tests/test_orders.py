from conftest import ALICE, BOB


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_requires_customer_header(client):
    assert client.get("/orders").status_code == 401


def test_lists_only_my_orders(client):
    ids = [o["id"] for o in client.get("/orders", headers=ALICE).get_json()]
    assert ids == [1001, 1003]


def test_cannot_read_someone_elses_order(client):
    assert client.get("/orders/1002", headers=ALICE).status_code == 404
    assert client.get("/orders/1002", headers=BOB).status_code == 200


def test_place_valid_order(client):
    resp = client.post("/orders", json={"sku": "TOPUP-10", "quantity": 3}, headers=ALICE)
    assert resp.status_code == 201
    assert resp.get_json()["total"] == 30.0


def test_rejects_invalid_order(client):
    resp = client.post("/orders", json={"sku": "TOPUP-10", "quantity": -1}, headers=ALICE)
    assert resp.status_code == 400
