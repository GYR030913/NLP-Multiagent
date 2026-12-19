"""End-to-end tests for the equipment lending CLI.

Every test drives app.py through a real subprocess (like a user would) and
points --data-dir at a fresh temporary directory, so persistence across
separate process invocations is genuinely exercised.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(os.path.dirname(HERE), "app.py")
PIN = "1234"


def iso(d):
    return d.isoformat()


class LendingCLITest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    # ---- helpers -----------------------------------------------------
    def run_app(self, *args, expect_ok=True, today=None):
        cmd = [sys.executable, APP, "--data-dir", self.data_dir]
        if today:
            cmd += ["--today", today]
        cmd += list(args)
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if expect_ok:
            self.assertEqual(
                proc.returncode, 0,
                "command failed: %r\nstdout=%s\nstderr=%s"
                % (cmd, proc.stdout, proc.stderr),
            )
        return proc

    def manager(self, *args, **kw):
        return self.run_app("--role", "manager", "--pin", PIN, *args, **kw)

    def data(self):
        with open(os.path.join(self.data_dir, "data.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def seed(self):
        self.run_app("seed")

    # ---- seed / items ------------------------------------------------
    def test_seed_creates_exactly_10_unique_items(self):
        self.seed()
        items = self.data()["items"]
        self.assertEqual(len(items), 10)
        ids = [i["id"] for i in items]
        self.assertEqual(len(set(ids)), 10, "item IDs must be unique")
        for item in items:
            self.assertIn(item["status"], ("available", "on_loan", "maintenance"))
            self.assertIn(item["category"], ("camera", "mic", "projector"))

    # ---- Rule 1 + due date ------------------------------------------
    def test_rule1_list_available_and_borrow_due_plus_7(self):
        self.seed()
        listing = self.run_app("list").stdout
        self.assertIn("CAM-01", listing)

        today = date(2026, 3, 2)  # fixed clock for an exact date check
        out = self.run_app(
            "borrow", "--member", "alice", "--item", "CAM-01",
            today=iso(today),
        ).stdout
        expected_due = iso(today + timedelta(days=7))
        self.assertIn(expected_due, out)

        loan = self.data()["loans"][0]
        self.assertEqual(loan["item"], "CAM-01")
        self.assertEqual(loan["member"], "alice")
        self.assertEqual(loan["borrowed_on"], iso(today))
        self.assertEqual(loan["due_date"], iso(today + timedelta(days=7)))
        self.assertFalse(loan["returned"])

        # borrowed item must disappear from the available listing
        listing2 = self.run_app("list").stdout
        self.assertNotIn("CAM-01", listing2)

    # ---- Rule 2: max two active loans -------------------------------
    def test_rule2_two_item_limit_and_return_frees_slot(self):
        self.seed()
        self.run_app("borrow", "--member", "alice", "--item", "CAM-01")
        self.run_app("borrow", "--member", "alice", "--item", "CAM-02")

        third = self.run_app("borrow", "--member", "alice", "--item", "CAM-03",
                             expect_ok=False)
        self.assertNotEqual(third.returncode, 0)
        self.assertIn("max 2", third.stderr)
        self.assertEqual(len(self.data()["loans"]), 2)

        # returning one frees a slot (return is a manager action)
        self.manager("return", "--item", "CAM-01")
        self.run_app("borrow", "--member", "alice", "--item", "CAM-03")
        active = [l for l in self.data()["loans"] if not l["returned"]]
        self.assertEqual(len(active), 2)

    # ---- Rule 3: outstanding + overdue + return ---------------------
    def test_rule3_outstanding_shows_fields_overdue_and_return_frees_item(self):
        self.seed()
        borrow_day = date(2026, 1, 1)
        self.run_app("borrow", "--member", "bob", "--item", "MIC-01",
                     today=iso(borrow_day))

        due = borrow_day + timedelta(days=7)
        # not yet overdue on the due date itself
        out = self.manager("outstanding", today=iso(due)).stdout
        self.assertIn("MIC-01", out)
        self.assertIn("bob", out)
        self.assertIn(iso(due), out)
        self.assertIn("no", out)

        # overdue one day later
        out2 = self.manager("outstanding", today=iso(due + timedelta(days=1))).stdout
        self.assertIn("yes", out2)

        # manager-only guard
        denied = self.run_app("--role", "member", "outstanding", expect_ok=False)
        self.assertNotEqual(denied.returncode, 0)

        self.manager("return", "--item", "MIC-01")
        self.assertIn("MIC-01", self.run_app("list").stdout)
        self.assertIn("No outstanding loans", self.manager("outstanding").stdout)

    # ---- Rule 4: maintenance ---------------------------------------
    def test_rule4_maintenance_excludes_and_rejects_then_off_restores(self):
        self.seed()
        self.manager("maintenance", "--item", "PROJ-01", "--on")
        self.assertNotIn("PROJ-01", self.run_app("list").stdout)

        rejected = self.run_app("borrow", "--member", "carol", "--item", "PROJ-01",
                                expect_ok=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn("maintenance", rejected.stderr)
        self.assertEqual(self.data()["loans"], [])

        self.manager("maintenance", "--item", "PROJ-01", "--off")
        self.assertIn("PROJ-01", self.run_app("list").stdout)
        self.run_app("borrow", "--member", "carol", "--item", "PROJ-01")

    def test_maintenance_rejected_for_non_manager(self):
        self.seed()
        denied = self.run_app("maintenance", "--item", "CAM-01", "--on", expect_ok=False)
        self.assertNotEqual(denied.returncode, 0)

    # ---- Persistence across separate processes ---------------------
    def test_restart_persistence_two_separate_invocations(self):
        # invocation 1: seed + borrow
        self.seed()
        self.run_app("borrow", "--member", "dave", "--item", "CAM-04")
        self.manager("maintenance", "--item", "MIC-03", "--on")

        # invocation 2 uses the very same data dir but a brand new process
        out = self.manager("outstanding").stdout
        self.assertIn("CAM-04", out)
        self.assertIn("dave", out)
        statuses_after_restart = {i["id"]: i["status"] for i in self.data()["items"]}
        self.assertEqual(statuses_after_restart["MIC-03"], "maintenance")

        listing = self.run_app("list").stdout
        self.assertNotIn("MIC-03", listing)  # maintenance survived restart
        myloans = self.run_app("myloans", "--member", "dave").stdout
        self.assertIn("CAM-04", myloans)

        statuses = {i["id"]: i["status"] for i in self.data()["items"]}
        self.assertEqual(statuses["CAM-04"], "on_loan")
        self.assertEqual(statuses["MIC-03"], "maintenance")


if __name__ == "__main__":
    unittest.main()
