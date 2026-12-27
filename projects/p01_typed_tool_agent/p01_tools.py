from langchain_core.tools import tool

ORDERS = {
    "A100": {"status": "shipped", "delivered_days_ago": None, "eta": "Friday"},
    "B200": {"status": "delivered", "delivered_days_ago": 10, "eta": None},
    "C300": {"status": "delivered", "delivered_days_ago": 45, "eta": None},
}


def get_order(order_id: str):
    """Fetch order information based on the provided order ID."""
    return ORDERS.get(order_id.strip().upper(), None)


@tool
def lookup_order(order_id: str):
    """Look up an order by its order ID, like A100.

    Use this when the customer asks about the status or details of their order.
    Returns the order details, or a NOT_FOUND message if no order matches.
    """
    order = get_order(order_id)
    if order is None:
        return f"NOT_FOUND: no order with id {order_id}"
    return f"status={order['status']}, delivered_days_ago={order['delivered_days_ago']}, eta={order['eta']}"


@tool
def refund_policy(days_since_delivery: int) -> str:
    """Provide the refund policy based on the number of days since delivery.

    Use this when the customer asks about the refund policy.
    It should reply only when the order status is "delivered" and the customer wants to know if they can get a refund.
    Returns a message indicating whether a refund is possible or not.
    """
    if days_since_delivery <= -1:
        return "INVALID"
    elif days_since_delivery <= 30:
        return "ELIGIBLE"
    else:
        return "NOT_ELIGIBLE"
