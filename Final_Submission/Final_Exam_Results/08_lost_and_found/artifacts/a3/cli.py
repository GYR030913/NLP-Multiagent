"""Command-line interface: non-interactive subcommands + interactive menu.

Python 3 standard library only.
"""

import argparse
import sys

from . import db
from .service import (
    LostFoundError,
    accept_claim,
    claim_item,
    dispose_item,
    get_claim,
    get_item,
    list_claims,
    list_conflicts,
    list_items,
    reject_claim,
    report_rows,
)


def _print_items(conn):
    rows = report_rows(conn)
    print("%-8s %-12s %-10s %-12s %-6s %-6s %-6s %s" % (
        "ID", "CATEGORY", "DATE", "STATUS", "MOCK", "PEND", "ACCP", "DESCRIPTION"))
    for r in rows:
        print("%-8s %-12s %-10s %-12s %-6s %-6s %-6s %s" % (
            r["id"], r["category"], r["date_found"], r["status"],
            "yes" if r["is_mock"] else "no", r["pending_claims"],
            r["accepted_claims"], r["description"]))


def _print_claim(c):
    print("Claim %d: item=%s member=%s state=%s created=%s note=%r" % (
        c["id"], c["item_id"], c["member"], c["state"], c["created_at"], c["note"]))


def _print_conflicts(conn):
    rows = list_conflicts(conn)
    if not rows:
        print("No unresolved conflicts.")
        return
    print("Unresolved conflicts:")
    for r in rows:
        print("  conflict %d: item %s (%s) status=%s | claim %d by %s (%s) vs "
              "claim %d by %s (%s) created=%s" % (
                  r["conflict_id"], r["item_id"], r["description"], r["item_status"],
                  r["claim_a_id"], r["member_a"], r["state_a"],
                  r["claim_b_id"], r["member_b"], r["state_b"], r["created_at"]))


def cmd_report(args, conn):
    _print_items(conn)
    claims = list_claims(conn)
    print("\nTotal claims: %d" % len(claims))
    _print_conflicts(conn)
    return 0


def cmd_claim(args, conn):
    claim, conflict = claim_item(conn, args.item, args.member, args.note or "")
    print("Claim filed successfully.")
    _print_claim(claim)
    item = get_item(conn, args.item)
    print("Item %s status is now %s." % (item["id"], item["status"]))
    if conflict:
        print("CONFLICT FLAGGED for organizer: item %s, claims %d (%s) and %d (%s)."
              % (conflict["item_id"], conflict["claim_a_id"], conflict["member_a"],
                 conflict["claim_b_id"], conflict["member_b"]))
    return 0


def cmd_status(args, conn):
    if args.claim:
        _print_claim(get_claim(conn, args.claim))
    if args.member:
        claims = list_claims(conn, args.member)
        if not claims:
            print("No claims for member %s." % args.member)
        for c in claims:
            _print_claim(c)
    return 0


def cmd_accept(args, conn):
    result = accept_claim(conn, args.claim)
    print("Claim %d ACCEPTED; item %s is now %s." % (
        args.claim, result["item"]["id"], result["item"]["status"]))
    if result["auto_rejected"]:
        print("Auto-rejected %d other pending claim(s) on this item." % result["auto_rejected"])
    _print_claim(result["claim"])
    return 0


def cmd_reject(args, conn):
    result = reject_claim(conn, args.claim)
    print("Claim %d REJECTED; item %s is now %s." % (
        args.claim, result["item"]["id"], result["item"]["status"]))
    _print_claim(result["claim"])
    return 0


def cmd_dispose(args, conn):
    item = dispose_item(conn, args.item)
    print("Item %s DISPOSED (status=%s)." % (item["id"], item["status"]))
    return 0


def cmd_conflicts(args, conn):
    _print_conflicts(conn)
    return 0


def build_parser():
    p = argparse.ArgumentParser(
        prog="python3 -m lostfound",
        description="Local lost-and-found log (SQLite, standard library only).",
    )
    p.add_argument("--db", default=None,
                   help="Path to SQLite DB (default: $LOSTFOUND_DB or ./lostfound.db)")
    sub = p.add_subparsers(dest="command")

    sp = sub.add_parser("report", help="Show all items, claim count, and conflicts")
    sp.set_defaults(func=cmd_report)

    sp = sub.add_parser("claim", help="File a member claim on an item")
    sp.add_argument("--item", required=True)
    sp.add_argument("--member", required=True)
    sp.add_argument("--note", default="")
    sp.set_defaults(func=cmd_claim)

    sp = sub.add_parser("status", help="Query claim state by claim id and/or member")
    sp.add_argument("--claim", type=int)
    sp.add_argument("--member")
    sp.set_defaults(func=cmd_status)

    sp = sub.add_parser("accept", help="Organizer: accept a pending claim")
    sp.add_argument("--claim", type=int, required=True)
    sp.set_defaults(func=cmd_accept)

    sp = sub.add_parser("reject", help="Organizer: reject a pending claim")
    sp.add_argument("--claim", type=int, required=True)
    sp.set_defaults(func=cmd_reject)

    sp = sub.add_parser("dispose", help="Organizer: dispose a stored item")
    sp.add_argument("--item", required=True)
    sp.set_defaults(func=cmd_dispose)

    sp = sub.add_parser("conflicts", help="Organizer: list unresolved conflicts")
    sp.set_defaults(func=cmd_conflicts)

    sp = sub.add_parser("interactive", help="Force interactive menu mode")
    sp.set_defaults(func=None)

    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    conn = db.open_database(args.db)
    try:
        if getattr(args, "func", None) is None:
            return interactive(conn)
        try:
            return args.func(args, conn)
        except LostFoundError as exc:
            print("ERROR: %s" % exc, file=sys.stderr)
            return 2
    finally:
        conn.close()


MENU = """
Lost-and-Found menu
  1) List items
  2) File a claim
  3) Check claim status
  4) List conflicts (organizer)
  5) Accept a claim (organizer)
  6) Reject a claim (organizer)
  7) Dispose a stored item (organizer)
  0) Quit
"""


def interactive(conn):
    """Simple menu loop used when the CLI is run with no subcommand."""
    print("Lost-and-Found interactive mode. Type 0 to quit.")
    while True:
        print(MENU)
        try:
            choice = input("Select an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return 0
        if choice == "0":
            print("Goodbye.")
            return 0
        try:
            if choice == "1":
                _print_items(conn)
            elif choice == "2":
                item_id = input("Item id (e.g. LF-001): ").strip()
                member = input("Your name: ").strip()
                note = input("Note (optional): ").strip()
                claim, conflict = claim_item(conn, item_id, member, note)
                print("Claim filed.")
                _print_claim(claim)
                print("Item status: %s" % get_item(conn, item_id)["status"])
                if conflict:
                    print("CONFLICT FLAGGED: claims %d vs %d on %s." % (
                        conflict["claim_a_id"], conflict["claim_b_id"], item_id))
            elif choice == "3":
                raw = input("Claim id (blank to search by member): ").strip()
                if raw:
                    _print_claim(get_claim(conn, int(raw)))
                else:
                    member = input("Member name: ").strip()
                    claims = list_claims(conn, member)
                    if not claims:
                        print("No claims for %s." % member)
                    for c in claims:
                        _print_claim(c)
            elif choice == "4":
                _print_conflicts(conn)
            elif choice == "5":
                cid = int(input("Claim id to accept: ").strip())
                res = accept_claim(conn, cid)
                print("Claim %d accepted; item %s is %s; auto-rejected %d." % (
                    cid, res["item"]["id"], res["item"]["status"], res["auto_rejected"]))
            elif choice == "6":
                cid = int(input("Claim id to reject: ").strip())
                res = reject_claim(conn, cid)
                print("Claim %d rejected; item %s is %s." % (
                    cid, res["item"]["id"], res["item"]["status"]))
            elif choice == "7":
                item_id = input("Item id to dispose: ").strip()
                item = dispose_item(conn, item_id)
                print("Item %s is now %s." % (item["id"], item["status"]))
            else:
                print("Unknown option; choose 0-7.")
        except LostFoundError as exc:
            print("ERROR: %s" % exc)
        except ValueError:
            print("ERROR: expected a numeric id.")
