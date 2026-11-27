"""
routes.py
---------
Defines all the API endpoints (the URLs) using FastAPI's APIRouter.

The router simply receives HTTP requests, hands the data to services.py for
the real work, and returns the result. FastAPI takes care of:
  - parsing the JSON body into Pydantic models (and validating it),
  - generating the interactive docs at /docs,
  - converting returned Python dicts/lists into JSON responses.

Custom exceptions from services are turned into HTTP status codes here.
"""

from fastapi import APIRouter, HTTPException

import services
from models import (
    MenuItem,
    OrderCreate,
    OrderStatusUpdate,
)

router = APIRouter()


# ---------------------------------------------------------------------------
# MENU ENDPOINTS
# ---------------------------------------------------------------------------
@router.get("/menu")
def get_menu():
    """Return the full menu."""
    return services.list_menu()


@router.get("/menu/{item_id}")
def get_menu_item(item_id: int):
    try:
        return services.get_menu_item(item_id)
    except services.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/menu", status_code=201)
def add_menu_item(item: MenuItem):
    try:
        return services.add_menu_item(item.model_dump())
    except services.ConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.put("/menu/{item_id}")
def update_menu_item(item_id: int, item: MenuItem):
    try:
        return services.update_menu_item(item_id, item.model_dump())
    except services.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except services.ConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.delete("/menu/{item_id}")
def delete_menu_item(item_id: int):
    try:
        return services.delete_menu_item(item_id)
    except services.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


# ---------------------------------------------------------------------------
# ORDER ENDPOINTS
# ---------------------------------------------------------------------------
@router.post("/orders", status_code=201)
def create_order(order: OrderCreate):
    try:
        return services.create_order(order.model_dump())
    except services.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except services.ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/orders")
def list_orders():
    return services.list_orders()


@router.get("/orders/{order_id}")
def get_order(order_id: int):
    try:
        return services.get_order(order_id)
    except services.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.put("/orders/{order_id}/status")
def update_order_status(order_id: int, update: OrderStatusUpdate):
    try:
        return services.update_order_status(order_id, update.status)
    except services.NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))