# Smart Canteen Ordering and Billing API

An educational prototype (MCA Python Programming project) built with **Python**
and **FastAPI**. Students can view a canteen menu, place orders, track order
status, and get an automatically calculated bill.

> This is a learning project. It does **not** process real payments.

---

## 1. Features

- **Menu CRUD** – list, add, update and delete menu items.
- **Order management** – create student orders, list/retrieve orders and update
  order status (`pending → preparing → ready → completed / cancelled`).
- **Billing** – automatic subtotal, a clearly documented **5% sample tax**, and
  final total.
- **Validation** – prices and quantities must be greater than zero; invalid
  values are rejected automatically.
- **JSON storage** – menu and orders are saved to `data/menu.json` and
  `data/orders.json` using **safe (atomic) file writes**.
- **Error handling** – proper HTTP status codes (400, 404, 409, 422).
- **Automated tests** – pytest + FastAPI `TestClient`.

---

## 2. Project structure

```
smart_canteen_api/
├── main.py          # Creates the FastAPI app and includes the routes
├── models.py        # Pydantic models + validation rules
├── routes.py        # API endpoints (URLs) using APIRouter
├── services.py      # Business logic (menu, orders, billing) + exceptions
├── storage.py       # Safe JSON read/write (atomic replace + lock)
├── tests/
│   └── test_main.py # pytest tests using TestClient
├── data/            # Created at runtime: menu.json, orders.json
└── README.md
```

---

## 3. What is provided by FastAPI / Pydantic vs custom code

| Provided by **FastAPI / Pydantic** | Written as **custom Python** |
|------------------------------------|------------------------------|
| Web server and routing (`@router.get`, etc.) | Menu / order / billing rules (`services.py`) |
| JSON body parsing and **automatic validation** (`Field(gt=0)`, `Literal`) | Safe atomic file writing (`storage.py`) |
| Auto-generated interactive docs at `/docs` | Custom exceptions → HTTP codes (`routes.py`) |
| JSON responses and HTTP status codes | Sequential order-id generation, tax calculation |

In short: **FastAPI + Pydantic handle the web and validation layer**, while the
**business logic, storage and tests are custom Python** using the standard
library.

---

## 4. Installation

```bash
# from the project folder
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install fastapi uvicorn pydantic pytest httpx
```

All these packages are already installed in the provided `.venv`.

---

## 5. Running the app

```bash
uvicorn main:app --reload
```

Then open:

- API root: <http://127.0.0.1:8000/>
- **Interactive docs (Swagger UI):** <http://127.0.0.1:8000/docs>

---

## 6. API endpoints

### Menu
| Method | Path | Description |
|--------|------|-------------|
| GET | `/menu` | List all menu items |
| GET | `/menu/{item_id}` | Get one item |
| POST | `/menu` | Add a new item (201) |
| PUT | `/menu/{item_id}` | Update an item |
| DELETE | `/menu/{item_id}` | Delete an item |

### Orders
| Method | Path | Description |
|--------|------|-------------|
| POST | `/orders` | Create an order (201) |
| GET | `/orders` | List all orders |
| GET | `/orders/{order_id}` | Get one order |
| PUT | `/orders/{order_id}/status` | Update order status |

### Example: create an order
```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{
        "student_name": "Kalpan",
        "items": [
          {"item_id": 1, "quantity": 2},
          {"item_id": 4, "quantity": 1}
        ]
      }'
```
Response includes `subtotal`, `tax` (5%) and `total`.

---

## 7. Billing logic (5% sample tax)

```
line_total = item_price * quantity
subtotal   = sum of all line_totals
tax        = subtotal * 0.05      # 5% sample tax (demo only)
total      = subtotal + tax
```

Example: 2 × Burger (70) + 1 × Sandwich (50) → subtotal 190, tax 9.5,
total **199.5**.

---

## 8. Validation rules

- `item_id`, `price` must be **greater than 0** (`Field(gt=0)`).
- `quantity` must be **at least 1** (`Field(gt=0)`).
- `student_name` and item `name` cannot be empty.
- Order `status` must be one of: `pending, preparing, ready, completed, cancelled`.
- Violations are rejected by Pydantic with **HTTP 422** automatically.

---

## 9. Running the tests

```bash
pytest -q
```

Tests use a temporary data folder, so your real `data/*.json` files are never
modified while testing.

---

## 10. Error codes

| Code | Meaning |
|------|---------|
| 400 | Business rule violated (e.g. ordering an unavailable item) |
| 404 | Requested menu item / order not found |
| 409 | Duplicate menu `item_id` |
| 422 | Request validation failed (negative price, zero quantity, bad status) |

## Running 
http://localhost:8000/docs#/default/create_order_orders_post
uvicorn main:app --reload --port 8001;  