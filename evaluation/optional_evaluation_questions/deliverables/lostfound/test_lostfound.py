"""Standard-library unittest suite for the lost-and-found app.

Run with:  python -m unittest -v test_lostfound
Maps one test method (or more) to each acceptance criterion.
"""

import os
import tempfile
import unittest

import lostfound
from lostfound import (
    LostFound,
    ItemUnavailableError,
    ClaimStateError,
)


class LostFoundTestBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.data_path = os.path.join(self._tmp.name, "lostfound_data.json")
        self.store = LostFound(self.data_path)

    def tearDown(self):
        self._tmp.cleanup()

    def fresh(self):
        """Re-instantiate from the same on-disk file (simulates restart)."""
        return LostFound(self.data_path)


class TestSeedData(LostFoundTestBase):
    def test_exactly_ten_items_unique_ids(self):
        items = self.store.list_items()
        self.assertEqual(len(items), 10)
        ids = [i["id"] for i in items]
        self.assertEqual(len(ids), len(set(ids)), "item ids must be unique")

    def test_all_four_statuses_present(self):
        statuses = {i["status"] for i in self.store.list_items()}
        self.assertEqual(
            statuses, {"stored", "claim_pending", "returned", "disposed"}
        )

    def test_each_item_has_required_fields(self):
        for item in self.store.list_items():
            for field in ("id", "category", "date_found", "description", "status"):
                self.assertIn(field, item)
                self.assertTrue(item[field] not in (None, ""))


class TestRule1FileAndStatus(LostFoundTestBase):
    def test_file_claim_on_stored_item_is_pending(self):
        self.assertEqual(self.store.get_item("LF-001")["status"], "stored")
        claim = self.store.file_claim("LF-001", "alice")
        self.assertEqual(claim["status"], "pending")
        self.assertEqual(claim["item_id"], "LF-001")
        self.assertFalse(claim["conflict"])
        # item moved to claim_pending
        self.assertEqual(self.store.get_item("LF-001")["status"], "claim_pending")
        # status visible
        self.assertEqual(self.store.claim_status(claim["claim_id"]), "pending")

    def test_accepted_and_rejected_status_are_visible(self):
        c = self.store.file_claim("LF-001", "alice")
        self.store.accept_claim(c["claim_id"])
        self.assertEqual(self.store.claim_status(c["claim_id"]), "accepted")
        c2 = self.store.file_claim("LF-002", "bob")
        self.store.reject_claim(c2["claim_id"])
        self.assertEqual(self.store.claim_status(c2["claim_id"]), "rejected")


class TestRule2Conflict(LostFoundTestBase):
    def test_second_member_claim_is_flagged_conflict_not_decided(self):
        first = self.store.file_claim("LF-002", "alice")
        self.assertFalse(first["conflict"])
        second = self.store.file_claim("LF-002", "bob")
        # recorded, still pending
        self.assertEqual(second["status"], "pending")
        self.assertTrue(second["conflict"])
        # no automatic decision: both pending, item still claim_pending
        self.assertEqual(self.store.claim_status(first["claim_id"]), "pending")
        self.assertEqual(self.store.claim_status(second["claim_id"]), "pending")
        self.assertEqual(self.store.get_item("LF-002")["status"], "claim_pending")
        # appears for organizer
        conflicts = self.store.list_conflicts()
        conflict_ids = {c["claim_id"] for c in conflicts}
        self.assertIn(second["claim_id"], conflict_ids)

    def test_same_member_reclaim_returns_existing(self):
        first = self.store.file_claim("LF-003", "alice")
        again = self.store.file_claim("LF-003", "alice")
        self.assertEqual(first["claim_id"], again["claim_id"])
        # no duplicate created
        self.assertEqual(len(self.store.claims_for_item("LF-003")), 1)


class TestRule3AcceptReject(LostFoundTestBase):
    def test_accept_marks_returned_and_single_accepted(self):
        c1 = self.store.file_claim("LF-003", "alice")
        c2 = self.store.file_claim("LF-003", "bob")
        self.assertTrue(c2["conflict"])
        self.store.accept_claim(c1["claim_id"])
        # item returned
        self.assertEqual(self.store.get_item("LF-003")["status"], "returned")
        # chosen claim accepted, other rejected
        self.assertEqual(self.store.claim_status(c1["claim_id"]), "accepted")
        self.assertEqual(self.store.claim_status(c2["claim_id"]), "rejected")
        # exactly one accepted claim for the item
        accepted = [c for c in self.store.claims_for_item("LF-003")
                    if c["status"] == "accepted"]
        self.assertEqual(len(accepted), 1)

    def test_second_accept_impossible(self):
        c1 = self.store.file_claim("LF-003", "alice")
        self.store.accept_claim(c1["claim_id"])
        # claim no longer pending -> cannot accept again
        with self.assertRaises(ClaimStateError):
            self.store.accept_claim(c1["claim_id"])
        # a brand new claim on returned item is refused
        with self.assertRaises(ItemUnavailableError):
            self.store.file_claim("LF-003", "carol")

    def test_reject_single_releases_item_to_stored(self):
        c = self.store.file_claim("LF-004", "alice")
        self.assertEqual(self.store.get_item("LF-004")["status"], "claim_pending")
        self.store.reject_claim(c["claim_id"])
        self.assertEqual(self.store.claim_status(c["claim_id"]), "rejected")
        self.assertEqual(self.store.get_item("LF-004")["status"], "stored")

    def test_reject_with_other_pending_keeps_claim_pending(self):
        c1 = self.store.file_claim("LF-004", "alice")
        c2 = self.store.file_claim("LF-004", "bob")
        self.store.reject_claim(c1["claim_id"])
        # other claim still pending, so item stays claim_pending
        self.assertEqual(self.store.get_item("LF-004")["status"], "claim_pending")
        self.assertEqual(self.store.claim_status(c2["claim_id"]), "pending")


class TestRule4DisposeAndRefusals(LostFoundTestBase):
    def test_dispose_stored_item(self):
        item = self.store.dispose_item("LF-006")
        self.assertEqual(item["status"], "disposed")
        self.assertEqual(self.store.get_item("LF-006")["status"], "disposed")

    def test_dispose_only_stored_items(self):
        # claim first so the item is claim_pending, not stored
        self.store.file_claim("LF-007", "alice")
        with self.assertRaises(ClaimStateError):
            self.store.dispose_item("LF-007")
        # already-returned and already-disposed seed items are refused too
        with self.assertRaises(ClaimStateError):
            self.store.dispose_item("LF-009")
        with self.assertRaises(ClaimStateError):
            self.store.dispose_item("LF-010")

    def test_claims_refused_on_disposed_and_returned(self):
        self.store.dispose_item("LF-006")
        with self.assertRaises(ItemUnavailableError):
            self.store.file_claim("LF-006", "alice")
        # LF-009 is seeded as returned
        with self.assertRaises(ItemUnavailableError):
            self.store.file_claim("LF-009", "bob")
        # LF-010 is seeded as disposed
        with self.assertRaises(ItemUnavailableError):
            self.store.file_claim("LF-010", "bob")

    def test_claim_refused_after_acceptance(self):
        c = self.store.file_claim("LF-008", "alice")
        self.store.accept_claim(c["claim_id"])
        with self.assertRaises(ItemUnavailableError):
            self.store.file_claim("LF-008", "bob")


class TestPersistence(LostFoundTestBase):
    def test_state_survives_reinstantiation(self):
        c = self.store.file_claim("LF-002", "alice")
        c2 = self.store.file_claim("LF-002", "bob")
        self.assertTrue(c2["conflict"])
        self.store.accept_claim(c["claim_id"])
        self.store.dispose_item("LF-006")
        expected_items = {i["id"]: i["status"] for i in self.store.list_items()}
        expected_claims = {x["claim_id"]: x["status"] for x in self.store.list_claims()}

        # Drop the object and re-instantiate from the same file (restart).
        del self.store
        restarted = self.fresh()

        self.assertEqual({i["id"]: i["status"] for i in restarted.list_items()},
                         expected_items)
        self.assertEqual({x["claim_id"]: x["status"] for x in restarted.list_claims()},
                         expected_claims)
        self.assertEqual(restarted.get_item("LF-002")["status"], "returned")
        self.assertEqual(restarted.get_item("LF-006")["status"], "disposed")
        self.assertEqual(restarted.claim_status(c["claim_id"]), "accepted")
        self.assertEqual(restarted.claim_status(c2["claim_id"]), "rejected")
        # ids remain unique and the store is still consistent after reload
        ids = [i["id"] for i in restarted.list_items()]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(restarted.list_items()), 10)

    def test_new_claim_id_continues_after_restart(self):
        c = self.store.file_claim("LF-001", "alice")
        del self.store
        restarted = self.fresh()
        c2 = restarted.file_claim("LF-002", "bob")
        self.assertNotEqual(c["claim_id"], c2["claim_id"])
        self.assertEqual(restarted.claim_status(c2["claim_id"]), "pending")
