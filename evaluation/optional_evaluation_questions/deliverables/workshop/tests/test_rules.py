"""Rule tests for the offline workshop registration system (stdlib only).

Run from the project root:
    python3 -m unittest discover -v

These tests import and exercise the real application logic in app.py and also
launch app.py in a subprocess; no registration rule is reimplemented here.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

import app  # noqa: E402  (real application under test)


class AppTestBase(unittest.TestCase):
    """Each test gets an isolated temporary JSON data file."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_path = os.path.join(self.tmp.name, "data.json")
        self.app = app.App(self.data_path)

    def tearDown(self):
        self.tmp.cleanup()

    def fresh_app(self):
        """Simulate a process restart: new instance, same data file."""
        return app.App(self.data_path)


class SeedTests(AppTestBase):
    def test_seed_exactly_three_sessions(self):
        self.assertEqual(len(self.app.sessions), 3)
        self.assertEqual([s["id"] for s in self.app.sessions], ["S1", "S2", "S3"])
        for s in self.app.sessions:
            self.assertTrue(s["title"])
            self.assertTrue(s.get("description"))
            self.assertGreater(s["capacity"], 0)
        self.assertTrue(os.path.exists(self.data_path))

    def test_seeded_session_s2_is_full(self):
        rows = {r["id"]: r for r in self.app.list_sessions()}
        self.assertEqual(rows["S2"]["capacity"], 2)
        self.assertEqual(rows["S2"]["confirmed"], 2)
        self.assertEqual(rows["S2"]["space_left"], 0)
        self.assertTrue(rows["S2"]["full"])
        self.assertFalse(rows["S1"]["full"])
        self.assertFalse(rows["S3"]["full"])


class MemberFlowTests(AppTestBase):
    def test_register_confirmed(self):
        res = self.app.register("dana", "S1")
        self.assertEqual(res["status"], app.CONFIRMED)
        self.assertEqual(app.CONFIRMED, "CONFIRMED")
        self.assertEqual(self.app.status_for("dana", "S1"), app.CONFIRMED)
        regs = self.app.my_registrations("dana")
        self.assertEqual([(r["session_id"], r["status"]) for r in regs],
                         [("S1", "CONFIRMED")])

    def test_duplicate_rejected_counts_unchanged(self):
        self.app.register("dana", "S1")
        s1 = self.app.get_session("S1")
        before = (list(s1["confirmed"]), list(s1["waiting"]))
        with self.assertRaises(app.AppError):
            self.app.register("dana", "S1")
        self.assertEqual(before, (s1["confirmed"], s1["waiting"]))
        self.assertEqual(self.app.status_for("dana", "S1"), app.CONFIRMED)

    def test_duplicate_on_full_session_preserves_waiting_order(self):
        self.app.register("w1", "S2")
        self.app.register("w2", "S2")
        s2 = self.app.get_session("S2")
        before = (list(s2["confirmed"]), list(s2["waiting"]))
        with self.assertRaises(app.AppError):
            self.app.register("w1", "S2")
        self.assertEqual(before, (s2["confirmed"], s2["waiting"]))
        self.assertEqual(s2["waiting"], ["w1", "w2"])

    def test_cancel_confirmed_without_waiting(self):
        self.app.register("dana", "S1")
        res = self.app.cancel("dana", "S1")
        self.assertEqual(res["status"], app.CONFIRMED)
        self.assertIsNone(res["promoted"])
        self.assertIsNone(self.app.status_for("dana", "S1"))

    def test_cancel_unknown_registration_rejected(self):
        with self.assertRaises(app.AppError):
            self.app.cancel("nobody", "S1")


class WaitingListTests(AppTestBase):
    def test_full_session_waiting_fifo(self):
        r1 = self.app.register("w1", "S2")
        r2 = self.app.register("w2", "S2")
        self.assertEqual(r1["status"], app.WAITING)
        self.assertEqual(r2["status"], app.WAITING)
        self.assertEqual(r1["waiting_position"], 1)
        self.assertEqual(r2["waiting_position"], 2)
        s2 = self.app.get_session("S2")
        self.assertEqual(s2["waiting"], ["w1", "w2"])
        self.assertEqual(len(s2["confirmed"]), 2)
        self.assertEqual(self.app.status_for("w1", "S2"), "WAITING")

    def test_cancel_promotes_earliest_waiting(self):
        self.app.register("w1", "S2")
        self.app.register("w2", "S2")
        res = self.app.cancel("alice", "S2")  # alice is seeded confirmed
        self.assertEqual(res["promoted"], "w1")
        s2 = self.app.get_session("S2")
        self.assertEqual(s2["confirmed"], ["bob", "w1"])
        self.assertEqual(s2["waiting"], ["w2"])
        self.assertEqual(self.app.status_for("w1", "S2"), "CONFIRMED")
        self.assertEqual(self.app.status_for("w2", "S2"), "WAITING")

    def test_waiting_cancel_does_not_promote(self):
        self.app.register("w1", "S2")
        self.app.register("w2", "S2")
        res = self.app.cancel("w1", "S2")
        self.assertEqual(res["status"], "WAITING")
        self.assertIsNone(res["promoted"])
        s2 = self.app.get_session("S2")
        self.assertEqual(s2["waiting"], ["w2"])
        self.assertEqual(len(s2["confirmed"]), 2)


class OrganizerTests(AppTestBase):
    def test_organizer_view_lists_confirmed_waiting_and_checkin(self):
        self.app.register("w1", "S2")
        self.app.check_in("alice", "S2")
        view = self.app.organizer_view("S2")
        self.assertEqual(view["id"], "S2")
        confirmed = {p["member"]: p["checked_in"] for p in view["confirmed"]}
        self.assertTrue(confirmed["alice"])
        self.assertFalse(confirmed["bob"])
        self.assertEqual(view["waiting"], ["w1"])

    def test_check_in_confirmed_ok(self):
        res = self.app.check_in("bob", "S2")
        self.assertTrue(res["checked_in"])
        self.assertFalse(res["already"])
        again = self.app.check_in("bob", "S2")
        self.assertTrue(again["already"])

    def test_check_in_waiting_rejected(self):
        self.app.register("w1", "S2")
        with self.assertRaises(app.AppError):
            self.app.check_in("w1", "S2")

    def test_check_in_unknown_rejected(self):
        with self.assertRaises(app.AppError):
            self.app.check_in("ghost", "S1")


class PersistenceTests(AppTestBase):
    def test_state_survives_new_instance(self):
        self.app.register("w1", "S2")
        self.app.register("w2", "S2")
        self.app.register("dana", "S1")
        self.app.check_in("dana", "S1")
        self.app.cancel("alice", "S2")  # promotes w1
        reloaded = self.fresh_app()
        s2 = reloaded.get_session("S2")
        self.assertEqual(s2["confirmed"], ["bob", "w1"])
        self.assertEqual(s2["waiting"], ["w2"])
        self.assertEqual(reloaded.status_for("w1", "S2"), "CONFIRMED")
        self.assertEqual(reloaded.status_for("w2", "S2"), "WAITING")
        s1 = reloaded.get_session("S1")
        self.assertIn("dana", s1["confirmed"])
        self.assertIn("dana", s1["checked_in"])

    def test_cli_subprocess_with_data_override(self):
        """Launch the real CLI process, exit immediately, check seeded file."""
        cli_data = os.path.join(self.tmp.name, "cli_data.json")
        proc = subprocess.run(
            [sys.executable, os.path.join(APP_DIR, "app.py"), "--data", cli_data],
            input="0\n", text=True, capture_output=True, timeout=30, cwd=APP_DIR,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(os.path.exists(cli_data))
        with open(cli_data, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(len(data["sessions"]), 3)
        by_id = {s["id"]: s for s in data["sessions"]}
        self.assertEqual(len(by_id["S2"]["confirmed"]), by_id["S2"]["capacity"])
        # New App instance loads that same file through the --data path.
        reloaded = app.App(cli_data)
        self.assertEqual(len(reloaded.sessions), 3)


if __name__ == "__main__":
    unittest.main()
