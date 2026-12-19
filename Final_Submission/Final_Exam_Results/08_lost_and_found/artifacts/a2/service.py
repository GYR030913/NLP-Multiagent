"""Domain rules for the lost-and-found log.

Python 3 standard library only. All public functions take an open sqlite3
connection from lostfound.db.open_database(). Errors raise LostFoundError
with a human-readable message.
"""

import datetime
import random
import re


class LostFoundError(Exception):
    """Raised for refused/invalid operations; message is user-facing."""


DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _row_to_dict(row):
    return {k: row[k] for k in row.keys()} if row is not None else None


def parse_date(value):
    """Validate an ISO YYYY-MM-DD date string. Raises LostFoundError if bad."""
    if not isinstance(value, str) or not DATE_RE.match(value):
        raise LostFoundError("Invalid date %r: expected ISO YYYY-MM-DD." % (value,))
    try:
        datetime.date.fromisoformat(value)
    except ValueError as exc:
        raise LostFoundError("Invalid date %r: %s" % (value, exc))
    return value


def _now():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def get_item(conn, item_id):
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        raise LostFoundError("No such item: %s" % item_id)
    return _row_to_dict(row)


def get_claim(conn, claim_id):
    row = conn.execute("SELECT * FROM claims WHERE id = ?", (claim_id,)).fetchone()
    if row is None:
        raise LostFoundError("No such claim: %s" % claim_id)
    return _row_to_dict(row)


def list_items(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM items ORDER BY id")]


def list_claims(conn, member=None):
    if member is None:
        rows = conn.execute("SELECT * FROM claims ORDER BY id").fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM claims WHERE member = ? ORDER BY id", (member,)
        ).fetchall()
    return [dict(r) for r in rows]


def list_conflicts(conn, unresolved_only=True):
    """Organizer view: conflict with item + both member names."""
    sql = """
        SELECT c.id AS conflict_id, c.item_id, c.created_at, c.resolved,
               ca.id AS claim_a_id, ca.member AS member_a, ca.state AS state_a,
               cb.id AS claim_b_id, cb.member AS member_b, cb.state AS state_b,
               i.description, i.status AS item_status
        FROM conflicts c
        JOIN claims ca ON ca.id = c.claim_a_id
        JOIN claims cb ON cb.id = c.claim_b_id
        JOIN items i ON i.id = c.item_id
    """
    if unresolved_only:
        sql += " WHERE c.resolved = 0"
    sql += " ORDER BY c.id"
    return [dict(r) for r in conn.execute(sql)]


def _pending_claims(conn, item_id):
    return [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM claims WHERE item_id = ? AND state = 'pending' ORDER BY id",
            (item_id,),
        )
    ]


def claim_item(conn, item_id, member, note=""):
    """Rule 1/2. File a member claim on a stored item; flag conflicts.

    Returns (claim_dict, conflict_dict_or_None).
    """
    member = (member or "").strip()
    if not member:
        raise LostFoundError("Member name is required.")
    item = get_item(conn, item_id)  # raises if missing
    if item["status"] == "returned":
        raise LostFoundError("Item %s has been returned; no new claims accepted." % item_id)
    if item["status"] == "disposed":
        raise LostFoundError("Item %s has been disposed; no new claims accepted." % item_id)

    existing = conn.execute(
        "SELECT * FROM claims WHERE item_id = ? AND member = ? AND state = 'pending'",
        (item_id, member),
    ).fetchone()
    if existing is not None:
        raise LostFoundError(
            "Member %s already has a pending claim (id %d) on %s."
            % (member, existing["id"], item_id)
        )

    pending = _pending_claims(conn, item_id)
    with conn:  # atomic transaction
        cur = conn.execute(
            "INSERT INTO claims (item_id, member, note, state, created_at)"
            " VALUES (?, ?, ?, 'pending', ?)",
            (item_id, member, note or "", _now()),
        )
        new_id = cur.lastrowid
        conn.execute(
            "UPDATE items SET status = 'claim_pending' WHERE id = ? AND status = 'stored'",
            (item_id,),
        )
        conflict = None
        if pending:
            other = pending[0]
            ccur = conn.execute(
                "INSERT INTO conflicts (item_id, claim_a_id, claim_b_id, created_at, resolved)"
                " VALUES (?, ?, ?, ?, 0)",
                (item_id, other["id"], new_id, _now()),
            )
            conflict = {
                "conflict_id": ccur.lastrowid,
                "item_id": item_id,
                "claim_a_id": other["id"],
                "member_a": other["member"],
                "claim_b_id": new_id,
                "member_b": member,
            }
    return get_claim(conn, new_id), conflict


def query_claim_by_id(conn, claim_id):
    return get_claim(conn, claim_id)


def query_claims_by_member(conn, member):
    return list_claims(conn, member)


def _check_no_second_acceptance(conn, item_id):
    n = conn.execute(
        "SELECT COUNT(*) FROM claims WHERE item_id = ? AND state = 'accepted'",
        (item_id,),
    ).fetchone()[0]
    if n > 0:
        raise LostFoundError("Item %s already has an accepted claim." % item_id)


def accept_claim(conn, claim_id):
    """Rule 3. Accept a pending claim atomically; auto-reject other pendings."""
    claim = get_claim(conn, claim_id)
    item = get_item(conn, claim["item_id"])
    if claim["state"] != "pending":
        raise LostFoundError(
            "Claim %d is %s, not pending; cannot accept." % (claim_id, claim["state"])
        )
    if item["status"] == "returned":
        raise LostFoundError(
            "Item %s is already returned; claim %d cannot be accepted again."
            % (item["id"], claim_id)
        )
    if item["status"] == "disposed":
        raise LostFoundError(
            "Item %s is disposed; claim %d cannot be accepted." % (item["id"], claim_id)
        )
    item_id = item["id"]
    with conn:
        _check_no_second_acceptance(conn, item_id)
        conn.execute("UPDATE claims SET state = 'accepted' WHERE id = ?", (claim_id,))
        rejected = conn.execute(
            "UPDATE claims SET state = 'rejected'"
            " WHERE item_id = ? AND state = 'pending' AND id != ?",
            (item_id, claim_id),
        ).rowcount
        conn.execute("UPDATE items SET status = 'returned' WHERE id = ?", (item_id,))
        conn.execute(
            "UPDATE conflicts SET resolved = 1 WHERE item_id = ? AND resolved = 0",
            (item_id,),
        )
    return {
        "claim": get_claim(conn, claim_id),
        "item": get_item(conn, item_id),
        "auto_rejected": rejected,
    }


def reject_claim(conn, claim_id):
    """Rule 3. Reject a pending claim; revert item to stored if no pendings remain."""
    claim = get_claim(conn, claim_id)
    item = get_item(conn, claim["item_id"])
    if claim["state"] != "pending":
        raise LostFoundError(
            "Claim %d is %s, not pending; cannot reject." % (claim_id, claim["state"])
        )
    if item["status"] in ("returned", "disposed"):
        raise LostFoundError(
            "Item %s is %s; claim %d cannot be rejected."
            % (item["id"], item["status"], claim_id)
        )
    item_id = item["id"]
    with conn:
        conn.execute("UPDATE claims SET state = 'rejected' WHERE id = ?", (claim_id,))
        remaining = conn.execute(
            "SELECT COUNT(*) FROM claims WHERE item_id = ? AND state = 'pending'",
            (item_id,),
        ).fetchone()[0]
        if remaining == 0:
            conn.execute(
                "UPDATE items SET status = 'stored' WHERE id = ? AND status = 'claim_pending'",
                (item_id,),
            )
            conn.execute(
                "UPDATE conflicts SET resolved = 1 WHERE item_id = ? AND resolved = 0",
                (item_id,),
            )
    return {"claim": get_claim(conn, claim_id), "item": get_item(conn, item_id)}


def dispose_item(conn, item_id):
    """Rule 4. Dispose only a stored item."""
    item = get_item(conn, item_id)
    if item["status"] != "stored":
        raise LostFoundError(
            "Item %s is %s; only stored items can be disposed."
            % (item_id, item["status"])
        )
    with conn:
        conn.execute("UPDATE items SET status = 'disposed' WHERE id = ?", (item_id,))
    return get_item(conn, item_id)


def invariant_accepted_claims(conn):
    """Return list of item_ids that violate at most-one-accepted-claim."""
    rows = conn.execute(
        "SELECT item_id, COUNT(*) AS n FROM claims WHERE state = 'accepted'"
        " GROUP BY item_id HAVING n > 1"
    ).fetchall()
    return [r["item_id"] for r in rows]


def run_edge_sequence(conn, seed=1234):
    """Randomized/edge-case sequence used by tests to stress the invariant."""
    rng = random.Random(seed)
    members = ["rand_alice", "rand_bob", "rand_carol"]
    for idx in range(12):
        item_id = "LF-%03d" % rng.randint(1, 9)
        member = members[idx % len(members)]
        try:
            claim_item(conn, item_id, member, "random step %d" % idx)
        except LostFoundError:
            pass
        pend = _pending_claims(conn, item_id)
        if pend and rng.random() < 0.5:
            target = rng.choice(pend)
            try:
                accept_claim(conn, target["id"])
            except LostFoundError:
                pass
        elif pend and rng.random() < 0.5:
            try:
                reject_claim(conn, rng.choice(pend)["id"])
            except LostFoundError:
                pass
    return invariant_accepted_claims(conn)


def report_rows(conn):
    """Return one summary row per item including claim counts."""
    rows = conn.execute("""
        SELECT i.id, i.category, i.date_found, i.description, i.status, i.is_mock,
               (SELECT COUNT(*) FROM claims c WHERE c.item_id = i.id AND c.state='pending') AS pending_claims,
               (SELECT COUNT(*) FROM claims c WHERE c.item_id = i.id AND c.state='accepted') AS accepted_claims
        FROM items i ORDER BY i.id
    """).fetchall()
    return [dict(r) for r in rows]
