"""SQLite persistence layer: schema, seeding, connection helpers.

Python 3 standard library only. No network access.
"""

import os
import sqlite3

DEFAULT_DB = "lostfound.db"
ENV_VAR = "LOSTFOUND_DB"

ITEM_STATUSES = ("stored", "claim_pending", "returned", "disposed")
CLAIM_STATES = ("pending", "accepted", "rejected")

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    date_found TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('stored','claim_pending','returned','disposed')),
    is_mock INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS claims (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id TEXT NOT NULL REFERENCES items(id),
    member TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    state TEXT NOT NULL CHECK (state IN ('pending','accepted','rejected')),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS conflicts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id TEXT NOT NULL REFERENCES items(id),
    claim_a_id INTEGER NOT NULL REFERENCES claims(id),
    claim_b_id INTEGER NOT NULL REFERENCES claims(id),
    created_at TEXT NOT NULL,
    resolved INTEGER NOT NULL DEFAULT 0
);
"""

# Exactly 10 clearly labelled mock items. Every description has the "MOCK" prefix
# and every row has is_mock = 1.
SEED_ITEMS = [
    ("LF-001", "electronics", "2026-11-02", "MOCK black wireless earbuds case", "stored"),
    ("LF-002", "clothing", "2026-11-03", "MOCK navy hoodie, size M", "stored"),
    ("LF-003", "stationery", "2026-11-05", "MOCK blue notebook with stickers", "stored"),
    ("LF-004", "keys", "2026-11-06", "MOCK keyring with two brass keys", "stored"),
    ("LF-005", "bag", "2026-11-08", "MOCK grey canvas tote bag", "stored"),
    ("LF-006", "water bottle", "2026-11-09", "MOCK steel water bottle 500ml", "stored"),
    ("LF-007", "electronics", "2026-11-10", "MOCK USB-C charger with cable", "claim_pending"),
    ("LF-008", "clothing", "2026-11-12", "MOCK red umbrella", "returned"),
    ("LF-009", "stationery", "2026-11-13", "MOCK green binder folder", "stored"),
    ("LF-010", "bag", "2026-11-15", "MOCK small black wallet", "disposed"),
]

# Pending claim matching the seeded claim_pending item LF-007 (created only on seed).
SEED_PENDING_CLAIM = (
    "LF-007",
    "seed_charlie",
    "MOCK seeded pending claim",
    "2026-11-10T09:00:00",
)


def resolve_db_path(explicit=None):
    """Priority: explicit argument > LOSTFOUND_DB env var > ./lostfound.db"""
    if explicit:
        return explicit
    return os.environ.get(ENV_VAR) or DEFAULT_DB


def connect(path=None):
    conn = sqlite3.connect(resolve_db_path(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def item_count(conn):
    return conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]


def seed_if_empty(conn):
    """Insert the 10 mock items and one seeded pending claim only if items is empty."""
    if item_count(conn) > 0:
        return False
    with conn:
        conn.executemany(
            "INSERT INTO items (id, category, date_found, description, status, is_mock)"
            " VALUES (?, ?, ?, ?, ?, 1)",
            SEED_ITEMS,
        )
        conn.execute(
            "INSERT INTO claims (item_id, member, note, state, created_at)"
            " VALUES (?, ?, ?, 'pending', ?)",
            SEED_PENDING_CLAIM,
        )
    return True


def open_database(path=None):
    """Connect, ensure schema, seed when empty. Returns an open connection."""
    conn = connect(path)
    init_db(conn)
    seed_if_empty(conn)
    return conn
