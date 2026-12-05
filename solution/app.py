"""Demo Orders API for the Copilot code review session (sample data only).

Demo simplification: the caller's customer ID comes from the X-Customer-Id header.
In a real service it would come from a verified identity token.
"""
import logging
import os
import sqlite3

import requests
import yaml
from flask import Flask, abort, jsonify, request

import orders

logger = logging.getLogger("orders-api")

PARTNER_EXPORT_URL = "https://partner.example.com/api/orders"


def current_customer():
    customer_id = request.headers.get("X-Customer-Id")
    if not customer_id:
        abort(401)
    return customer_id


def create_app(db_path=":memory:"):
    app = Flask(__name__)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    orders.init_db(conn)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/orders")
    def my_orders():
        return jsonify(orders.list_orders(conn, current_customer()))

    @app.get("/orders/search")
    def search():
        customer_id = current_customer()
        term = request.args.get("q", "")
        return jsonify(orders.search_orders(conn, customer_id, term))

    @app.get("/orders/<int:order_id>")
    def order_detail(order_id):
        customer_id = current_customer()
        order = orders.get_order(conn, order_id)
        if order is None or order["customer_id"] != customer_id:
            abort(404)
        return jsonify(order)

    @app.get("/orders/<int:order_id>/invoice")
    def invoice(order_id):
        customer_id = current_customer()
        order = orders.get_order(conn, order_id)
        if order is None or order["customer_id"] != customer_id:
            abort(404)
        return jsonify(
            invoice_for=order["id"],
            bill_to=order["customer_email"],
            sku=order["sku"],
            quantity=order["quantity"],
            total=order["total"],
        )

    @app.post("/orders")
    def place_order():
        customer_id = current_customer()
        data = request.get_json(silent=True)
        errors = orders.validate_order(data)
        if errors:
            return jsonify(errors=errors), 400
        return jsonify(orders.create_order(conn, customer_id, data)), 201

    @app.post("/orders/export")
    def export_orders():
        customer_id = current_customer()
        payload = {"customer_id": customer_id, "orders": orders.list_orders(conn, customer_id)}
        logger.info("Exporting %d orders for customer %s", len(payload["orders"]), customer_id)
        if request.args.get("dry_run") == "1":
            return jsonify(exported=len(payload["orders"]), dry_run=True)
        api_key = os.environ.get("EXPORT_API_KEY")
        if not api_key:
            return jsonify(error="export is not configured"), 503
        resp = requests.post(
            PARTNER_EXPORT_URL, json=payload, headers={"X-Api-Key": api_key}, timeout=10
        )
        return jsonify(exported=len(payload["orders"]), partner_status=resp.status_code)

    @app.post("/orders/import")
    def import_orders():
        customer_id = current_customer()
        try:
            items = yaml.safe_load(request.get_data(as_text=True))
            created = orders.bulk_import(conn, customer_id, items)
        except (yaml.YAMLError, ValueError) as exc:
            return jsonify(error=str(exc).splitlines()[0]), 400
        return jsonify(imported=created), 201

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
