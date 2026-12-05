"""Security tests: each one fails on the seeded PR branch and passes after the fixes."""
import logging
import pathlib

from conftest import ALICE

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_other_customer_cannot_read_invoice(client):            # finding 2
    resp = client.get("/orders/1002/invoice", headers={"X-Customer-Id": "C-001"})
    assert resp.status_code == 404


def test_search_cannot_be_used_to_read_other_customers(client):  # finding 1
    payload = "x' OR customer_id != '"
    found = client.get("/orders/search", query_string={"q": payload}, headers=ALICE).get_json()
    assert all(o["customer_id"] == "C-001" for o in found)


def test_no_hard_coded_export_key():                            # finding 3
    assert "exp-live-" not in (ROOT / "app.py").read_text()


def test_import_rejects_python_objects(client):                 # finding 4
    body = "!!python/object/apply:os.getcwd []"
    resp = client.post("/orders/import", data=body, headers=ALICE)
    assert resp.status_code == 400


def test_export_does_not_log_email(client, caplog):             # finding 5
    with caplog.at_level(logging.INFO, logger="orders-api"):
        client.post("/orders/export?dry_run=1", headers=ALICE)
    assert "alice@example.com" not in caplog.text


def test_debug_off_by_default():                                # finding 6
    assert 'debug=True' not in (ROOT / "app.py").read_text()


def test_import_rejects_invalid_items(client):                  # finding 7
    body = "- sku: TOPUP-10\n  quantity: -5\n"
    resp = client.post("/orders/import", data=body, headers=ALICE)
    assert resp.status_code == 400
