"""
models.py
---------
All Pydantic models live here.

Pydantic (a FastAPI dependency) is what gives us automatic request
validation. When a client sends the wrong type of data (for example a
negative price), Pydantic rejects the request *before* our own code runs
and FastAPI returns a clear 422 error message.

We use `Field(...)` to add extra rules such as "price must be > 0".
These rules are enforced by Pydantic, not by custom code.
"""

from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# MENU MODELS
# ---------------------------------------------------------------------------
class MenuItem(BaseModel):
    """A single food/drink item on the canteen menu."""

    # gt=0 means "greater than 0" -> item_id and price cannot be zero/negative.
    item_id: int = Field(gt=0, description="Unique positive id for the item")
    name: str = Field(min_length=1, description="Name of the food item")
    price: float = Field(gt=0, description="Price in rupees (must be > 0)")
    available: bool = Field(True, description="Is the item currently available?")


# ---------------------------------------------------------------------------
# ORDER MODELS
# ---------------------------------------------------------------------------
class OrderItem(BaseModel):
    """One line inside an order: which item and how many."""

    item_id: int = Field(gt=0, description="Menu item id being ordered")
    quantity: int = Field(gt=0, description="How many units (must be >= 1)")


class OrderCreate(BaseModel):
    """The data a student sends when placing a new order."""

    student_name: str = Field(min_length=1, description="Name of the student")
    # min_length=1 means at least one item must be ordered.
    items: list[OrderItem] = Field(min_length=1, description="Items to order")


# These are the only allowed status values. Pydantic checks the value is one
# of these; anything else is rejected automatically.
OrderStatus = Literal["pending", "preparing", "ready", "completed", "cancelled"]


class OrderStatusUpdate(BaseModel):
    """Used to change the status of an existing order."""

    status: OrderStatus = Field(description="New status for the order")