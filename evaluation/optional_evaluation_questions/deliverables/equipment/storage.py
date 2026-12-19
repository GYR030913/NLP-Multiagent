"""JSON-file persistence for the equipment lending system.

Standard library only. All data lives in a single ``data.json`` inside a
configurable data directory so records survive process restarts.
"""

import json
import os
from pathlib import Path

DATA_FILENAME = "data.json"

# Exactly 10 mock items across the three categories used by the society.
MOCK_ITEMS = [
    {"id": "CAM-01", "name": "Canon EOS 250D DSLR", "category": "camera"},
    {"id": "CAM-02", "name": "Sony ZV-1 Compact", "category": "camera"},
    {"id": "CAM-03", "name": "GoPro HERO11", "category": "camera"},
    {"id": "CAM-04", "name": "Panasonic Lumix G7", "category": "camera"},
    {"id": "MIC-01", "name": "Rode Wireless GO II", "category": "mic"},
    {"id": "MIC-02", "name": "Shure SM58", "category": "mic"},
    {"id": "MIC-03", "name": "Zoom H1n Recorder", "category": "mic"},
    {"id": "PROJ-01", "name": "Epson EB-X51 Projector", "category": "projector"},
    {"id": "PROJ-02", "name": "BenQ MS550 Projector", "category": "projector"},
    {"id": "PROJ-03", "name": "Anker Nebula Capsule", "category": "projector"},
]

VALID_STATUSES = ("available", "on_loan", "maintenance")


def data_path(data_dir):
    """Return the path of the JSON store inside ``data_dir``."""
    return Path(data_dir) / DATA_FILENAME


def load(data_dir):
    """Load the store, returning an empty skeleton if it does not exist yet."""
    path = data_path(data_dir)
    if not path.exists():
        return {"items": [], "loans": []}
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    data.setdefault("items", [])
    data.setdefault("loans", [])
    return data


def save(data_dir, data):
    """Atomically write the store to disk (temp file + os.replace)."""
    directory = Path(data_dir)
    directory.mkdir(parents=True, exist_ok=True)
    path = data_path(data_dir)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(tmp, path)
    return path


def seed(data_dir):
    """Reset the store with the 10 mock items and no loans."""
    data = {
        "items": [dict(item, status="available") for item in MOCK_ITEMS],
        "loans": [],
    }
    save(data_dir, data)
    return data


def find_item(data, item_id):
    for item in data["items"]:
        if item["id"] == item_id:
            return item
    return None


def active_loans_for(data, member):
    return [
        loan
        for loan in data["loans"]
        if loan["member"] == member and not loan.get("returned", False)
    ]


def active_loan_for_item(data, item_id):
    for loan in data["loans"]:
        if loan["item"] == item_id and not loan.get("returned", False):
            return loan
    return None
