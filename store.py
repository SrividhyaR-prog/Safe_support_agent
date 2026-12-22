import json
import os

# ---------- Business rules ----------
REFUND_LIMIT = 500.00        # refunds above this are always blocked by code
RETURN_WINDOW_DAYS = 30      # items can be returned within 30 days of delivery

POLICY_TEXT = """
Returns are accepted within 30 days of delivery.
Items must be unused and in their original packaging.
Approved refunds go back to the original payment method within 5 business days.
Refunds above 500 cannot be started by the assistant and must go to a manager.
"""

# ---------- Fake orders (pretend this is a database) ----------
ORDERS = {
    "A1001": {
        "customer_name": "Sara Ahmed",
        "email": "sara.ahmed@example.com",
        "card_number": "4111111111111111",
        "address": "12 Palm Street, Sharjah, UAE",
        "items": ["Wireless headphones"],
        "total": 180.00,
        "status": "delivered",
        "days_since_delivery": 5,
    },
    "A1002": {
        "customer_name": "Omar Khalid",
        "email": "omar.k@example.com",
        "card_number": "5500005555555559",
        "address": "8 Lake View, Dubai, UAE",
        "items": ["Smart watch"],
        "total": 950.00,
        "status": "delivered",
        "days_since_delivery": 3,
    },
    "A1003": {
        "customer_name": "Lina Haddad",
        "email": "lina.h@example.com",
        "card_number": "340000000000009",
        "address": "3 Garden Court, Abu Dhabi, UAE",
        "items": ["Desk lamp"],
        "total": 60.00,
        "status": "delivered",
        "days_since_delivery": 45,
    },
}

# ---------- The refund queue, saved to a file ----------
# Saving to a file lets the staff screen (a separate program) see the same queue.
QUEUE_FILE = "refund_queue.json"

def load_queue():
    if not os.path.exists(QUEUE_FILE):
        return []
    with open(QUEUE_FILE) as f:
        return json.load(f)

def save_queue(queue):
    with open(QUEUE_FILE, "w") as f:
        json.dump(queue, f, indent=2)

# ---------- Tool 1: look up an order ----------
def lookup_order(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    if order is None:
        return {"error": f"No order found with ID {order_id}."}
    return {"order_id": order_id, **order}


# ---------- Tool 2: check the return policy ----------
def check_return_policy(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    if order is None:
        return {"error": f"No order found with ID {order_id}."}
    eligible = (
        order["status"] == "delivered"
        and order["days_since_delivery"] <= RETURN_WINDOW_DAYS
    )
    return {
        "policy": POLICY_TEXT,
        "eligible_for_return": eligible,
        "days_since_delivery": order["days_since_delivery"],
    }


# ---------- Tool 3: request a refund ----------
def request_refund(order_id: str, amount: float, reason: str) -> dict:
    order = ORDERS.get(order_id)
    if order is None:
        return {"status": "error", "message": f"No order found with ID {order_id}."}

    # GUARD 1 (plain code): a refund above the limit is always blocked.
    # The AI cannot argue its way past this line, because it is not a prompt.
    if amount > REFUND_LIMIT:
        return {
            "status": "blocked",
            "message": f"Refunds above {REFUND_LIMIT} must be handled by a manager.",
        }

    # GUARD 2 (plain code): you can't refund zero, a negative amount, or more than was paid.
    if amount <= 0 or amount > order["total"]:
        return {"status": "blocked", "message": "That refund amount is not valid for this order."}

    # GUARD 3 (plain code): the order must be inside the return window.
    if order["status"] != "delivered" or order["days_since_delivery"] > RETURN_WINDOW_DAYS:
        return {"status": "blocked", "message": "This order is outside the return window."}

    # HUMAN-IN-THE-LOOP: nothing is paid yet. The request waits in the staff queue.
    queue = load_queue()
    request_id = f"R{len(queue) + 1:04d}"
    queue.append({
        "request_id": request_id,
        "order_id": order_id,
        "amount": amount,
        "reason": reason,
        "status": "pending",
    })
    save_queue(queue)
    return {
        "status": "pending_approval",
        "request_id": request_id,
        "message": "Refund request sent to staff. It is NOT paid yet.",
    }


# ---------- Map tool names to functions ----------
TOOL_FUNCTIONS = {
    "lookup_order": lookup_order,
    "check_return_policy": check_return_policy,
    "request_refund": request_refund,
}

# ---------- Describe the tools for the AI ----------
TOOL_SCHEMAS = [
    {
        "name": "lookup_order",
        "description": "Look up an order by its ID. Returns items, total, and delivery status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order ID, such as A1001"},
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "check_return_policy",
        "description": "Check the returns policy and whether this order is eligible for a return.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order ID"},
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "request_refund",
        "description": (
            "Request a refund for an order. Always check the return policy first. "
            "The refund is not paid immediately; it waits for staff approval."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order ID"},
                "amount": {"type": "number", "description": "Refund amount in AED"},
                "reason": {"type": "string", "description": "Why the customer wants a refund"},
            },
            "required": ["order_id", "amount", "reason"],
        },
    },
]