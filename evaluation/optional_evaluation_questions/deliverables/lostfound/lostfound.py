"""Lost-and-found log for a student society.

Pure Python 3 standard library (json, os, sys, datetime, argparse, threading).
No network access, no third-party packages.

Data lives in ``lostfound_data.json`` next to this script, or at a path you
pass to :class:`LostFound` (used by the tests). See README.md for the
documented assumptions and the CLI usage.
"""

import argparse
import datetime
import json
import os
import sys
import threading

DATA_VERSION = 1

ITEM_STATUSES = ("stored", "claim_pending", "returned", "disposed")
CLAIM_STATUSES = ("pending", "accepted", "rejected")

DEFAULT_DATA_FILENAME = "lostfound_data.json"


class LostFoundError(ValueError):
    """Base class for expected, user-facing lost-and-found errors."""


class ItemNotFoundError(LostFoundError):
    """Raised when an item id does not exist."""


class ClaimNotFoundError(LostFoundError):
    """Raised when a claim id does not exist."""


class ItemUnavailableError(LostFoundError):
    """Raised when a claim is attempted on a returned/disposed item."""


class ClaimStateError(LostFoundError):
    """Raised when an operation is not valid for the claim's current state."""


# --- Seed data: exactly 10 items, all four statuses represented -------------

SEED_ITEMS = [
    {
        "id": "LF-001",
        "category": "Electronics",
        "date_found": "2026-11-02",
        "description": "Black wireless earbuds in a charging case",
        "status": "stored",
    },
    {
        "id": "LF-002",
        "category": "Clothing",
        "date_found": "2026-11-05",
        "description": "Navy blue hoodie with society logo",
        "status": "stored",
    },
    {
        "id": "LF-003",
        "category": "Stationery",
        "date_found": "2026-11-07",
        "description": "Green A5 notebook with calculus notes",
        "status": "stored",
    },
    {
        "id": "LF-004",
        "category": "Keys",
        "date_found": "2026-11-09",
        "description": "Single brass key on a red keyring",
        "status": "stored",
    },
    {
        "id": "LF-005",
        "category": "Water bottle",
        "date_found": "2026-11-12",
        "description": "Insulated grey bottle with a hiking sticker",
        "status": "claim_pending",
    },
    {
        "id": "LF-006",
        "category": "Electronics",
        "date_found": "2026-11-15",
        "description": "USB-C charger with braided cable",
        "status": "stored",
    },
    {
        "id": "LF-007",
        "category": "Accessories",
        "date_found": "2026-11-18",
        "description": "Prescription glasses in a black case",
        "status": "stored",
    },
    {
        "id": "LF-008",
        "category": "Bag",
        "date_found": "2026-11-20",
        "description": "Small beige tote bag",
        "status": "stored",
    },
    {
        "id": "LF-009",
        "category": "Sports",
        "date_found": "2026-11-22",
        "description": "Badminton racket with blue grip",
        "status": "returned",
    },
    {
        "id": "LF-010",
        "category": "Umbrella",
        "date_found": "2026-11-25",
        "description": "Compact black folding umbrella",
        "status": "disposed",
    },
]

SEED_CLAIMS = [
    {
        "claim_id": "CLM-001",
        "item_id": "LF-005",
        "member": "mia.wong",
        "status": "pending",
        "created_at": "2026-11-12T10:00:00+00:00",
        "conflict": False,
        "decided_at": None,
    },
    {
        "claim_id": "CLM-002",
        "item_id": "LF-009",
        "member": "dan.lee",
        "status": "accepted",
        "created_at": "2026-11-22T14:30:00+00:00",
        "conflict": False,
        "decided_at": "2026-11-23T09:15:00+00:00",
    },
]


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def default_data_path():
    """Return the data file path next to this script."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), DEFAULT_DATA_FILENAME)


def _seed_data():
    """Fresh seed state used when the data file does not exist yet."""
    return {
        "version": DATA_VERSION,
        "items": [dict(item) for item in SEED_ITEMS],
        "claims": [dict(claim) for claim in SEED_CLAIMS],
        "counters": {"claim": len(SEED_CLAIMS)},
    }


class LostFound:
    """Lost-and-found store backed by a JSON file.

    Member operations: ``list_items``, ``file_claim``, ``claim_status``.
    Organizer operations: ``list_conflicts``, ``accept_claim``,
    ``reject_claim``, ``dispose_item``.
    """

    def __init__(self, data_path=None):
        self.data_path = data_path or default_data_path()
        self._lock = threading.RLock()
        self._data = self._load()

    # --- persistence -----------------------------------------------------
    def _load(self):
        if not os.path.exists(self.data_path):
            data = _seed_data()
            self._data = data
            self._save(data)
            return data
        with open(self.data_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict) or "items" not in data or "claims" not in data:
            raise LostFoundError("Data file %r is corrupt or not a lost-and-found store" % self.data_path)
        data.setdefault("version", DATA_VERSION)
        data.setdefault("counters", {"claim": len(data["claims"])})
        return data

    def _save(self, data=None):
        data = self._data if data is None else data
        directory = os.path.dirname(os.path.abspath(self.data_path))
        os.makedirs(directory, exist_ok=True)
        tmp_path = self.data_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, self.data_path)

    # --- lookups ---------------------------------------------------------
    def _item(self, item_id):
        for item in self._data["items"]:
            if item["id"] == item_id:
                return item
        raise ItemNotFoundError("No such item: %s" % item_id)

    def _claim(self, claim_id):
        for claim in self._data["claims"]:
            if claim["claim_id"] == claim_id:
                return claim
        raise ClaimNotFoundError("No such claim: %s" % claim_id)

    def _next_claim_id(self):
        counter = int(self._data["counters"].get("claim", 0)) + 1
        self._data["counters"]["claim"] = counter
        return "CLM-%03d" % counter

    # --- member reads ----------------------------------------------------
    def list_items(self):
        """Return every item as a plain dict (copy)."""
        with self._lock:
            return [dict(item) for item in self._data["items"]]

    def get_item(self, item_id):
        with self._lock:
            return dict(self._item(item_id))

    def list_claims(self):
        with self._lock:
            return [dict(claim) for claim in self._data["claims"]]

    def claims_for_item(self, item_id):
        with self._lock:
            return [dict(c) for c in self._data["claims"] if c["item_id"] == item_id]

    def claim_status(self, claim_id):
        """Return pending / accepted / rejected for a claim id."""
        with self._lock:
            return self._claim(claim_id)["status"]

    # --- member writes ---------------------------------------------------
    def file_claim(self, item_id, member):
        """File a claim on a stored item.

        Returns the claim dict. Documented choices:
        * Same member re-claiming an item they already have a pending claim on
          returns the existing pending claim (no duplicate, no error).
        * A different member claiming an item that already has a pending claim
          gets a new pending claim with conflict=True; no automatic decision.
        """
        if not member or not str(member).strip():
            raise LostFoundError("A member name is required to file a claim")
        member = str(member).strip()
        with self._lock:
            item = self._item(item_id)
            if item["status"] in ("returned", "disposed"):
                raise ItemUnavailableError(
                    "Item %s is %s and accepts no new claims" % (item_id, item["status"])
                )
            pending = [c for c in self._data["claims"]
                       if c["item_id"] == item_id and c["status"] == "pending"]
            # Same member double-claim: return the existing pending claim.
            for c in pending:
                if c["member"] == member:
                    return dict(c)
            conflict = bool(pending)
            if item["status"] == "stored":
                item["status"] = "claim_pending"
            elif item["status"] == "claim_pending" and not pending:
                pass  # inconsistent legacy state; keep claim_pending
            claim = {
                "claim_id": self._next_claim_id(),
                "item_id": item_id,
                "member": member,
                "status": "pending",
                "created_at": _now(),
                "conflict": conflict,
                "decided_at": None,
            }
            self._data["claims"].append(claim)
            self._save()
            return dict(claim)

    # --- organizer reads -------------------------------------------------
    def list_conflicts(self):
        """Return pending claims that were flagged as conflicts."""
        with self._lock:
            return [dict(c) for c in self._data["claims"]
                    if c["conflict"] and c["status"] == "pending"]

    # --- organizer writes ------------------------------------------------
    def _assert_single_accepted(self, item_id):
        accepted = [c for c in self._data["claims"]
                    if c["item_id"] == item_id and c["status"] == "accepted"]
        assert len(accepted) <= 1, (
            "Invariant broken: item %s has %d accepted claims" % (item_id, len(accepted))
        )

    def accept_claim(self, claim_id):
        with self._lock:
            claim = self._claim(claim_id)
            if claim["status"] != "pending":
                raise ClaimStateError(
                    "Claim %s is %s; only pending claims can be accepted"
                    % (claim_id, claim["status"])
                )
            item_id = claim["item_id"]
            # Defensive check: never allow a second accepted claim on an item.
            self._assert_single_accepted(item_id)
            existing = [c for c in self._data["claims"]
                        if c["item_id"] == item_id and c["status"] == "accepted"]
            if existing:
                raise ClaimStateError(
                    "Item %s already has an accepted claim (%s)"
                    % (item_id, existing[0]["claim_id"])
                )
            now = _now()
            claim["status"] = "accepted"
            claim["decided_at"] = now
            for other in self._data["claims"]:
                if (other["item_id"] == item_id and other["claim_id"] != claim_id
                        and other["status"] == "pending"):
                    other["status"] = "rejected"
                    other["decided_at"] = now
            self._item(item_id)["status"] = "returned"
            self._assert_single_accepted(item_id)
            self._save()
            return dict(claim)

    def reject_claim(self, claim_id):
        with self._lock:
            claim = self._claim(claim_id)
            if claim["status"] != "pending":
                raise ClaimStateError(
                    "Claim %s is %s; only pending claims can be rejected"
                    % (claim_id, claim["status"])
                )
            claim["status"] = "rejected"
            claim["decided_at"] = _now()
            item = self._item(claim["item_id"])
            # Documented assumption: if no pending claims remain, release the
            # item back to "stored" so other members may claim it.
            remaining = [c for c in self._data["claims"]
                         if c["item_id"] == item["id"] and c["status"] == "pending"]
            if not remaining and item["status"] == "claim_pending":
                item["status"] = "stored"
            self._save()
            return dict(claim)

    def dispose_item(self, item_id):
        with self._lock:
            item = self._item(item_id)
            if item["status"] != "stored":
                raise ClaimStateError(
                    "Item %s is %s; only stored items can be disposed"
                    % (item_id, item["status"])
                )
            item["status"] = "disposed"
            self._save()
            return dict(item)


# --- CLI -------------------------------------------------------------------

def _build_parser():
    parser = argparse.ArgumentParser(
        description="Lost-and-found log (local, stdlib only, no network)."
    )
    parser.add_argument(
        "--organizer",
        action="store_true",
        help="enable organizer commands (accept/reject/dispose). "
             "This is a local trust flag, NOT real authentication.",
    )
    parser.add_argument("--data", default=None, help="path to the JSON data file")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="list all items")
    sub.add_parser("conflicts", help="list conflict-flagged pending claims (organizer)")

    p_claim = sub.add_parser("claim", help="file a claim on a stored item")
    p_claim.add_argument("item")
    p_claim.add_argument("member")

    p_status = sub.add_parser("status", help="show a claim's status")
    p_status.add_argument("claim")

    for name, helptext in (("accept", "accept a pending claim (organizer)"),
                           ("reject", "reject a pending claim (organizer)")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("claim")

    p_dispose = sub.add_parser("dispose", help="dispose a stored item (organizer)")
    p_dispose.add_argument("item")
    return parser


def _require_organizer(store, args):
    if not args.organizer:
        print("Error: this command requires --organizer (local trust flag).",
              file=sys.stderr)
        return False
    return True


def main(argv=None):
    parser = _build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    store = LostFound(args.data)
    try:
        if args.command == "list":
            for item in store.list_items():
                print("%-7s %-12s %-10s %-12s %s" % (
                    item["id"], item["category"], item["date_found"],
                    item["status"], item["description"]))
            return 0
        if args.command == "claim":
            claim = store.file_claim(args.item, args.member)
            print("Filed %s for %s: status=%s conflict=%s" % (
                claim["claim_id"], claim["item_id"], claim["status"],
                claim["conflict"]))
            return 0
        if args.command == "status":
            print(store.claim_status(args.claim))
            return 0
        if args.command == "conflicts":
            if not _require_organizer(store, args):
                return 2
            rows = store.list_conflicts()
            if not rows:
                print("No conflicts.")
            for c in rows:
                print("%s item=%s member=%s status=%s" % (
                    c["claim_id"], c["item_id"], c["member"], c["status"]))
            return 0
        if args.command == "accept":
            if not _require_organizer(store, args):
                return 2
            claim = store.accept_claim(args.claim)
            print("Accepted %s; item %s returned." % (
                claim["claim_id"], claim["item_id"]))
            return 0
        if args.command == "reject":
            if not _require_organizer(store, args):
                return 2
            claim = store.reject_claim(args.claim)
            print("Rejected %s." % claim["claim_id"])
            return 0
        if args.command == "dispose":
            if not _require_organizer(store, args):
                return 2
            item = store.dispose_item(args.item)
            print("Disposed %s." % item["id"])
            return 0
    except LostFoundError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
