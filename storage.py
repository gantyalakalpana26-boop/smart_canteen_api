"""
storage.py
----------
Handles saving and loading data to/from JSON files.

This is custom Python code (the standard `json`, `os`, `tempfile` and
`threading` modules). FastAPI/Pydantic are NOT involved here.

Why "safe file writing"?
If the program crashes halfway through writing a file, the file could be
left half-empty and all data would be lost. To avoid this we:
  1. Write the new data to a temporary file first.
  2. Atomically replace the real file with the temp file using os.replace().
os.replace() is atomic on the same filesystem, so the real file is either
the old complete version or the new complete version - never a broken one.

A threading.Lock is used so that if two requests try to write at the same
time they do not overwrite each other.
"""

import copy
import json
import os
import tempfile
import threading
from typing import Any

# One shared lock for the whole app. Protects read-modify-write cycles.
lock = threading.Lock()

# Environment variable lets tests point to a temporary folder instead of the
# real "data" folder, so running tests never touches real data.
DEFAULT_DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def data_dir() -> str:
    """Return the folder where JSON files are stored."""
    return os.environ.get("SMART_CANTEEN_DATA_DIR", DEFAULT_DATA_DIR)


def _file_path(filename: str) -> str:
    return os.path.join(data_dir(), filename)


def load_data(filename: str, default: list) -> list:
    """Load a JSON list from a file. Returns `default` if file is missing/broken."""
    path = _file_path(filename)
    if not os.path.exists(path):
        # Return a COPY so callers can mutate the result without ever
        # changing the shared default (which would leak between requests).
        return copy.deepcopy(default)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, ValueError):
        # If the file is corrupted, fall back to a copy of the default.
        return copy.deepcopy(default)


def save_data(filename: str, data: list) -> None:
    """Safely write a Python list to a JSON file (atomic replace)."""
    os.makedirs(data_dir(), exist_ok=True)  # make sure the folder exists
    path = _file_path(filename)
    folder = os.path.dirname(path)

    # Step 1: write to a temporary file in the SAME folder (same filesystem).
    fd, tmp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())  # force data to disk before replacing
        # Step 2: atomically swap the temp file into place.
        os.replace(tmp_path, path)
    except Exception:
        # If anything fails, remove the leftover temp file and re-raise.
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise