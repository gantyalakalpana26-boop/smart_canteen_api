"""
main.py
-------
Application entry point.

This file creates the FastAPI app and connects the routes defined in
routes.py. Run the app with:

    uvicorn main:app --reload

FastAPI provides the web server, request parsing, validation (via Pydantic)
and the auto-generated interactive docs at /docs.
"""

from fastapi import FastAPI

from routes import router

app = FastAPI(
    title="Smart Canteen Ordering and Billing API",
    description="An educational prototype for ordering canteen food and billing.",
    version="1.0.0",
)

# Attach all the endpoints defined in routes.py to the app.
app.include_router(router)


@app.get("/")
def root():
    """Simple welcome message so the root URL is not empty."""
    return {"message": "Welcome to the Smart Canteen API. See /docs for endpoints."}