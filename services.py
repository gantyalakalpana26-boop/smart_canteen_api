"""
services.py
-----------
The "brain" of the app: all business logic lives here.

This is custom Python code. It is separate from the web routes so the logic
can be tested and reused without HTTP.

The services raise simple custom exceptions (NotFoundError, ConflictError,
ValidationError). The routes layer (routes.py / main.py) converts these into
proper HTTP status codes. This keeps business rules independent of the web.
"""

import storage

MENU_FILE = "menu.json"
ORDERS_FILE = "orders.json"

# 5% sample tax. This is a fixed demo rate for the educational prototype.
TAX_RATE = 0.05

# Default menu used the first time the app runs (kept from the original code).
DEFAULT_MENU = [
    {"item_id": 1, "name": "Burger", "price": 70, "available": True},
    {"item_id": 2, "name": "Pizza", "price": 150, "available": True},
    {"item_id": 3, "name": "Pasta", "price": 120, "available": False},
    {"item_id": 4, "name": "Sandwich", "price": 50, "available": True},
    {"item_id": 5, "name": "Salad", "price": 80, "available": True},
]


# ---------------------------------------------------------------------------
# Custom exceptions (translated to HTTP codes in the routes layer)
# ---------------------------------------------------------------------------
class NotFoundError(Exception):
    """Raised when a requested item/order does not exist -> 404."""


class ConflictError(Exception):
    """Raised on duplicate ids or invalid state -> 409."""


class ValidationError(Exception):
    """Raised for business-rule violations -> 400."""


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------
def _load_menu() -> list:
    menu = storage.load_data(MENU_FILE, DEFAULT_MENU)
    return menu


def _save_menu(menu: list) -> None:
    storage.save_data(MENU_FILE, menu)


def _load_orders() -> list:
    return storage.load_data(ORDERS_FILE, [])


def _save_orders(orders: list) -> None:
    storage.save_data(ORDERS_FILE, orders)


def _find_item(menu: list, item_id: int) -> dict:
    for item in menu:
        if item["item_id"] == item_id:
            return item
    raise NotFoundError(f"Menu item {item_id} not found")


# ---------------------------------------------------------------------------
# MENU CRUD
# ---------------------------------------------------------------------------
def list_menu() -> list:
    return _load_menu()


def get_menu_item(item_id: int) -> dict:
    with storage.lock:
        return _find_item(_load_menu(), item_id)


def add_menu_item(data: dict) -> dict:
    with storage.lock:
        menu = _load_menu()
        # item_id must be unique.
        if any(item["item_id"] == data["item_id"] for item in menu):
            raise ConflictError(f"Menu item {data['item_id']} already exists")
        menu.append(data)
        _save_menu(menu)
        return data


def update_menu_item(item_id: int, data: dict) -> dict:
    with storage.lock:
        menu = _load_menu()
        item = _find_item(menu, item_id)
        item.update(data)  # overwrite fields with new values
        _save_menu(menu)
        return item


def delete_menu_item(item_id: int) -> dict:
    with storage.lock:
        menu = _load_menu()
        item = _find_item(menu, item_id)  # raises 404 if missing
        menu.remove(item)
        _save_menu(menu)
        return item


# ---------------------------------------------------------------------------
# BILLING
# ---------------------------------------------------------------------------
def calculate_bill(lines: list) -> dict:
    """
    Given prepared order lines (each with price, quantity, line_total),
    compute subtotal, 5% tax and final total.
    """
    subtotal = sum(line["line_total"] for line in lines)
    tax = round(subtotal * TAX_RATE, 2)  # 5% sample tax
    total = round(subtotal + tax, 2)
    return {"subtotal": round(subtotal, 2), "tax": tax, "total": total}


# ---------------------------------------------------------------------------
# ORDERS
# ---------------------------------------------------------------------------
def create_order(data: dict) -> dict:
    with storage.lock:
        menu = _load_menu()
        orders = _load_orders()

        prepared_lines = []
        for wanted in data["items"]:
            # Reuse menu lookup; raises 404 if the item does not exist.
            menu_item = _find_item(menu, wanted["item_id"])
            if not menu_item["available"]:
                raise ValidationError(
                    f"Item {menu_item['name']} is not available"
                )
            quantity = wanted["quantity"]
            line_total = round(menu_item["price"] * quantity, 2)
            prepared_lines.append(
                {
                    "item_id": menu_item["item_id"],
                    "name": menu_item["name"],
                    "price": menu_item["price"],
                    "quantity": quantity,
                    "line_total": line_total,
                }
            )

        bill = calculate_bill(prepared_lines)

        # Generate a new sequential order id.
        new_id = max((o["order_id"] for o in orders), default=0) + 1

        order = {
            "order_id": new_id,
            "student_name": data["student_name"],
            "items": prepared_lines,
            "status": "pending",
            "subtotal": bill["subtotal"],
            "tax": bill["tax"],
            "total": bill["total"],
        }
        orders.append(order)
        _save_orders(orders)
        return order


def list_orders() -> list:
    with storage.lock:
        return _load_orders()


def get_order(order_id: int) -> dict:
    with storage.lock:
        orders = _load_orders()
        for order in orders:
            if order["order_id"] == order_id:
                return order
        raise NotFoundError(f"Order {order_id} not found")


def update_order_status(order_id: int, new_status: str) -> dict:
    with storage.lock:
        orders = _load_orders()
        for order in orders:
            if order["order_id"] == order_id:
                order["status"] = new_status
                _save_orders(orders)
                return order
        raise NotFoundError(f"Order {order_id} not found")