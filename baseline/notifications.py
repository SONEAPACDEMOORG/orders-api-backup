"""Sends order notifications to a partner webhook (not called in the demo)."""
import os

import requests


def notify_partner(order_id: int) -> int:
    url = os.environ.get("PARTNER_WEBHOOK_URL", "https://partner.example.com/hooks/orders")
    resp = requests.post(url, json={"order_id": order_id}, timeout=10)
    return resp.status_code
