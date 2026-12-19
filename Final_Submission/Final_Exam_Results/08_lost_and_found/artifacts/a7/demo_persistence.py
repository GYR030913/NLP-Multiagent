"""True-restart persistence demo for the lost-and-found log (stdlib only).

The parent process creates a fresh temp DB, then runs TWO separate child
Python processes against the same DB file:
  * child 1 files claims, including a two-member conflict, prints a JSON snapshot.
  * child 2 (a brand new process, after child 1 exited) reopens the same DB file,
    prints a JSON snapshot.
The parent asserts the snapshots are identical and that the claims/statuses/
conflicts survived the restart. It also runs the CLI in a third subprocess.

Run: python3 demo_persistence.py
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def snapshot(conn):
    from lostfound import service

    return {
        "items": {i["id"]: i["status"] for i in service.list_items(conn)},
        "claims": [
            {k: c[k] for k in ("id", "item_id", "member", "state")}
            for c in service.list_claims(conn)
        ],
        "conflicts": [
            {k: c[k] for k in ("conflict_id", "item_id", "member_a", "member_b")}
            for c in service.list_conflicts(conn, unresolved_only=False)
        ],
    }


def phase1(db_path):
    from lostfound import db as dbmod
    from lostfound.service import claim_item

    conn = dbmod.open_database(db_path)
    try:
        claim_item(conn, "LF-001", "alice", "my earbuds")
        claim_item(conn, "LF-001", "bob", "found those earbuds")
        claim_item(conn, "LF-002", "carol", "the hoodie is mine")
        snap = snapshot(conn)
    finally:
        conn.close()
    print(json.dumps(snap, sort_keys=True))
    return 0


def phase2(db_path):
    from lostfound import db as dbmod

    conn = dbmod.open_database(db_path)
    try:
        snap = snapshot(conn)
    finally:
        conn.close()
    print(json.dumps(snap, sort_keys=True))
    return 0


def main(argv):
    if len(argv) == 3 and argv[1] == "--phase1":
        return phase1(argv[2])
    if len(argv) == 3 and argv[1] == "--phase2":
        return phase2(argv[2])
    if len(argv) != 1:
        print("usage: python3 demo_persistence.py", file=sys.stderr)
        return 2

    tmpdir = tempfile.mkdtemp(prefix="lf-demo-")
    db_path = os.path.join(tmpdir, "demo.db")
    print("Temp DB: %s" % db_path)

    def run_child(flag):
        proc = subprocess.run(
            [sys.executable, os.path.abspath(__file__), flag, db_path],
            capture_output=True, text=True, cwd=HERE,
        )
        if proc.returncode != 0:
            print(proc.stdout)
            print(proc.stderr, file=sys.stderr)
            raise SystemExit("child %s failed with exit %d" % (flag, proc.returncode))
        return json.loads(proc.stdout.strip().splitlines()[-1])

    snap1 = run_child("--phase1")
    print("PASS: process 1 filed claims on LF-001 (alice, bob) and LF-002 (carol) and exited")

    snap2 = run_child("--phase2")
    print("PASS: process 2 (fresh interpreter) reopened the same DB file")

    assert snap1 == snap2, "snapshot mismatch across restart:\n%r\n%r" % (snap1, snap2)
    print("PASS: claims, item statuses and conflicts read back identically after restart")

    assert snap2["items"]["LF-001"] == "claim_pending"
    assert snap2["items"]["LF-002"] == "claim_pending"
    print("PASS: item statuses persisted (LF-001=%s, LF-002=%s)" % (
        snap2["items"]["LF-001"], snap2["items"]["LF-002"]))

    states = {(c["member"], c["item_id"]): c["state"] for c in snap2["claims"]}
    assert states[("alice", "LF-001")] == "pending"
    assert states[("bob", "LF-001")] == "pending"
    assert states[("carol", "LF-002")] == "pending"
    print("PASS: %d claims persisted with states intact" % len(snap2["claims"]))

    conflict_pairs = {(c["member_a"], c["member_b"]) for c in snap2["conflicts"]}
    assert ("alice", "bob") in conflict_pairs, conflict_pairs
    print("PASS: conflict flag alice-vs-bob on LF-001 persisted for the organizer")

    cli = subprocess.run(
        [sys.executable, "-m", "lostfound", "--db", db_path, "conflicts"],
        capture_output=True, text=True, cwd=HERE,
    )
    assert cli.returncode == 0, cli.stderr
    assert "alice" in cli.stdout and "bob" in cli.stdout, cli.stdout
    print("PASS: third process ran CLI 'conflicts' and listed both members")

    print("ALL PERSISTENCE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
