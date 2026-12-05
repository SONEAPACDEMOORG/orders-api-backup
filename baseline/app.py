"""Demo Orders API for the Copilot code review session (sample data only).

Demo simplification: the caller's customer ID comes from the X-Customer-Id header.
In a real service it would come from a verified identity token.
"""
import os
import sqlite3

from flask import Flask, abort, jsonify, request

import orders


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

    @app.get("/orders/<int:order_id>")
    def order_detail(order_id):
        customer_id = current_customer()
        order = orders.get_order(conn, order_id)
        if order is None or order["customer_id"] != customer_id:
            abort(404)
        return jsonify(order)

    @app.post("/orders")
    def place_order():
        customer_id = current_customer()
        data = request.get_json(silent=True)
        errors = orders.validate_order(data)
        if errors:
            return jsonify(errors=errors), 400
        return jsonify(orders.create_order(conn, customer_id, data)), 201

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
