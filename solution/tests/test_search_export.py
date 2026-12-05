from conftest import ALICE, BOB


def test_search_finds_my_order(client):
    found = client.get("/orders/search?q=ROUTER", headers=BOB).get_json()
    assert [o["id"] for o in found] == [1002]


def test_invoice_for_my_order(client):
    resp = client.get("/orders/1001/invoice", headers=ALICE)
    assert resp.status_code == 200
    assert resp.get_json()["total"] == 9.98


def test_export_dry_run(client):
    resp = client.post("/orders/export?dry_run=1", headers=ALICE)
    assert resp.get_json() == {"exported": 2, "dry_run": True}


def test_import_orders(client):
    body = "- sku: TOPUP-10\n  quantity: 2\n- sku: SIM-PREPAID\n  quantity: 1\n"
    resp = client.post("/orders/import", data=body, headers=ALICE)
    assert resp.status_code == 201
    assert len(resp.get_json()["imported"]) == 2
