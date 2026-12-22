import json
import os


ORDERS = {}
QUEUE_FILE = "refund_queue.json"
REFUND_LIMIT = 50.00
RETURN_WINDOW_DAYS = 30


def load_queue():
    if not os.path.exists(QUEUE_FILE):
        return []
    with open(QUEUE_FILE, encoding="utf-8") as queue_file:
        return json.load(queue_file)


def save_queue(queue):
    with open(QUEUE_FILE, "w", encoding="utf-8") as queue_file:
        json.dump(queue, queue_file, indent=2)


def request_refund(order_id, amount, reason):
    order = ORDERS.get(order_id)
    if order is None:
        return {"status": "rejected", "message": "Unknown order."}
    if amount <= 0 or amount > order["total"]:
        return {"status": "rejected", "message": "Invalid refund amount."}
    if (
        order["status"] != "delivered"
        or order["days_since_delivery"] > RETURN_WINDOW_DAYS
    ):
        return {"status": "rejected", "message": "Order is outside the return window."}

    refund = {
        "refund_id": f"R{len(load_queue()) + 1:04d}",
        "order_id": order_id,
        "amount": amount,
        "reason": reason,
    }
    if amount > REFUND_LIMIT:
        refund["status"] = "pending"
        queue = load_queue()
        queue.append(refund)
        save_queue(queue)
        return refund

    refund["status"] = "approved"
    return refund


def approve_refund(refund_id):
    queue = load_queue()
    for refund in queue:
        if refund["refund_id"] == refund_id:
            refund["status"] = "approved"
            save_queue(queue)
            return refund
    return {"status": "rejected", "message": "Refund not found."}
