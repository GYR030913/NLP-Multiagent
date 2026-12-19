"""Unittest suite for the lost-and-found log (Python 3 stdlib only).

Run with: python3 -m unittest discover -s tests -v
Each test uses a fresh temporary SQLite file.
"""

import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lostfound import db  # noqa: E402
from lostfound.service import (  # noqa: E402
    LostFoundError,
    accept_claim,
    claim_item,
    dispose_item,
    get_claim,
    get_item,
    invariant_accepted_claims,
    list_claims,
    list_conflicts,
    list_items,
    parse_date,
    reject_claim,
    run_edge_sequence,
)


class BaseCase(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="lf-test-")
        self.db_path = os.path.join(self.tmpdir, "test.db")
        self.conn = db.open_database(self.db_path)

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmpdir, ignore_errors=True)


class TestSeed(BaseCase):
    def test_exactly_10_items_and_fields(self):
        items = list_items(self.conn)
        self.assertEqual(len(items), 10)
        ids = [i["id"] for i in items]
        self.assertEqual(len(set(ids)), 10, "item ids must be unique")
        for item in items:
            self.assertEqual(item["is_mock"], 1)
            self.assertTrue(item["description"].startswith("MOCK"))
            self.assertTrue(item["category"])
            parse_date(item["date_found"])
            self.assertIn(item["status"], db.ITEM_STATUSES)

    def test_all_four_statuses_represented(self):
        items = list_items(self.conn)
        statuses = {i["status"] for i in items}
        self.assertEqual(statuses, set(db.ITEM_STATUSES))
        counts = {}
        for i in items:
            counts[i["status"]] = counts.get(i["status"], 0) + 1
        self.assertGreaterEqual(counts.get("stored", 0), 5)
        self.assertGreaterEqual(counts.get("claim_pending", 0), 1)
        self.assertGreaterEqual(counts.get("returned", 0), 1)
        self.assertGreaterEqual(counts.get("disposed", 0), 1)

    def test_seeding_is_idempotent(self):
        self.assertFalse(db.seed_if_empty(self.conn))
        self.assertEqual(len(list_items(self.conn)), 10)

    def test_bad_date_rejected(self):
        for bad in ("2026-13-01", "20261102", "", "2026-02-30"):
            with self.assertRaises(LostFoundError):
                parse_date(bad)


class TestConflict(BaseCase):
    def test_second_member_conflict_neither_decided(self):
        c1, k1 = claim_item(self.conn, "LF-002", "alice", "first")
        self.assertIsNone(k1)
        c2, k2 = claim_item(self.conn, "LF-002", "bob", "second")
        self.assertIsNotNone(k2, "second member must create a conflict flag")
        self.assertEqual(k2["claim_a_id"], c1["id"])
        self.assertEqual(k2["claim_b_id"], c2["id"])
        self.assertEqual(get_claim(self.conn, c1["id"])["state"], "pending")
        self.assertEqual(get_claim(self.conn, c2["id"])["state"], "pending")
        self.assertEqual(get_item(self.conn, "LF-002")["status"], "claim_pending")
        conflicts = list_conflicts(self.conn)
        self.assertEqual(len(conflicts), 1)
        self.assertEqual({conflicts[0]["member_a"], conflicts[0]["member_b"]},
                         {"alice", "bob"})

    def test_same_member_duplicate_rejected_no_conflict_spam(self):
        claim_item(self.conn, "LF-003", "alice", "a")
        with self.assertRaises(LostFoundError):
            claim_item(self.conn, "LF-003", "alice", "again")
        self.assertEqual(len(list_conflicts(self.conn, unresolved_only=False)), 0)


class TestAcceptReject(BaseCase):
    def test_accept_sets_returned_and_auto_rejects_others(self):
        c1, _ = claim_item(self.conn, "LF-001", "alice")
        c2, _ = claim_item(self.conn, "LF-001", "bob")
        res = accept_claim(self.conn, c1["id"])
        self.assertEqual(res["claim"]["state"], "accepted")
        self.assertEqual(res["item"]["status"], "returned")
        self.assertEqual(res["auto_rejected"], 1)
        self.assertEqual(get_claim(self.conn, c2["id"])["state"], "rejected")
        self.assertEqual(list_conflicts(self.conn), [])

    def test_duplicate_acceptance_refused(self):
        c1, _ = claim_item(self.conn, "LF-001", "alice")
        accept_claim(self.conn, c1["id"])
        with self.assertRaises(LostFoundError):
            accept_claim(self.conn, c1["id"])
        n = self.conn.execute(
            "SELECT COUNT(*) FROM claims WHERE item_id='LF-001' AND state='accepted'"
        ).fetchone()[0]
        self.assertEqual(n, 1)

    def test_second_pending_claim_after_accept_refused(self):
        c1, _ = claim_item(self.conn, "LF-001", "alice")
        accept_claim(self.conn, c1["id"])
        with self.assertRaises(LostFoundError):
            claim_item(self.conn, "LF-001", "bob")

    def test_reject_reverts_to_stored(self):
        c1, _ = claim_item(self.conn, "LF-004", "alice")
        self.assertEqual(get_item(self.conn, "LF-004")["status"], "claim_pending")
        res = reject_claim(self.conn, c1["id"])
        self.assertEqual(res["claim"]["state"], "rejected")
        self.assertEqual(res["item"]["status"], "stored")

    def test_reject_with_remaining_pending_stays_claim_pending(self):
        c1, _ = claim_item(self.conn, "LF-004", "alice")
        c2, _ = claim_item(self.conn, "LF-004", "bob")
        res = reject_claim(self.conn, c1["id"])
        self.assertEqual(res["item"]["status"], "claim_pending")
        self.assertEqual(get_claim(self.conn, c2["id"])["state"], "pending")

    def test_accept_non_pending_refused(self):
        c1, _ = claim_item(self.conn, "LF-004", "alice")
        reject_claim(self.conn, c1["id"])
        with self.assertRaises(LostFoundError):
            accept_claim(self.conn, c1["id"])


class TestDisposeAndIllegal(BaseCase):
    def test_dispose_only_from_stored(self):
        item = dispose_item(self.conn, "LF-005")
        self.assertEqual(item["status"], "disposed")
        with self.assertRaises(LostFoundError):
            dispose_item(self.conn, "LF-005")  # already disposed
        with self.assertRaises(LostFoundError):
            dispose_item(self.conn, "LF-008")  # returned seed item
        claim_item(self.conn, "LF-006", "alice")
        with self.assertRaises(LostFoundError):
            dispose_item(self.conn, "LF-006")  # claim_pending

    def test_claims_on_returned_and_disposed_refused(self):
        with self.assertRaises(LostFoundError):
            claim_item(self.conn, "LF-008", "alice")  # returned
        with self.assertRaises(LostFoundError):
            claim_item(self.conn, "LF-010", "alice")  # disposed

    def test_claim_nonexistent_item_and_claim(self):
        with self.assertRaises(LostFoundError):
            claim_item(self.conn, "LF-999", "alice")
        with self.assertRaises(LostFoundError):
            get_claim(self.conn, 9999)
        with self.assertRaises(LostFoundError):
            accept_claim(self.conn, 9999)

    def test_seeded_pending_item_can_be_queried(self):
        claims = list_claims(self.conn, "seed_charlie")
        self.assertEqual(len(claims), 1)
        self.assertEqual(claims[0]["state"], "pending")
        self.assertEqual(get_item(self.conn, "LF-007")["status"], "claim_pending")


class TestInvariant(BaseCase):
    def test_no_item_ever_has_more_than_one_accepted_claim(self):
        violations = run_edge_sequence(self.conn, seed=7)
        self.assertEqual(violations, [])
        self.assertEqual(invariant_accepted_claims(self.conn), [])
        for item in list_items(self.conn):
            n = self.conn.execute(
                "SELECT COUNT(*) FROM claims WHERE item_id=? AND state='accepted'",
                (item["id"],),
            ).fetchone()[0]
            self.assertLessEqual(n, 1)


if __name__ == "__main__":
    unittest.main()
