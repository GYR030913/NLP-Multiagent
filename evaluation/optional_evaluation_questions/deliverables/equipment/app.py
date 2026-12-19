#!/usr/bin/env python3
"""Equipment lending system - simple offline CLI (Python standard library only).

Roles
-----
* Member  : identified by --member (alice, bob, carol, ...). Any non-empty
            member id is accepted so the society can add people later.
* Manager : authenticate with --role manager. Default manager PIN is
            "1234" (constant MANAGER_PIN). Supplied via --pin.

All state lives in <data-dir>/data.json so it survives restarts.
"""

import argparse
import sys
from datetime import date, datetime, timedelta

import storage

MANAGER_PIN = "1234"
LOAN_DAYS = 7
DEFAULT_DATA_DIR = "data"
DATE_FMT = "%Y-%m-%d"


def parse_date(value):
    """Parse an ISO date string, raising argparse-friendly errors."""
    try:
        return datetime.strptime(value, DATE_FMT).date()
    except (TypeError, ValueError):
        raise SystemExit("error: dates must be ISO YYYY-MM-DD, got %r" % (value,))


def today():
    """Current local date. ``--today`` lets tests pin the clock."""
    return date.today()


def emit(text):
    print(text)


def require_manager(args):
    if args.role != "manager":
        raise SystemExit("error: this command requires --role manager")
    if args.pin != MANAGER_PIN:
        raise SystemExit("error: invalid manager PIN")


def require_member(args):
    if not args.member:
        raise SystemExit("error: --member is required")


def refresh_overdue(loan, as_of):
    """Return a copy of ``loan`` with a computed overdue flag."""
    enriched = dict(loan)
    if loan.get("returned"):
        enriched["overdue"] = False
    else:
        due = parse_date(loan["due_date"])
        enriched["overdue"] = as_of > due
    return enriched


def cmd_seed(args):
    storage.seed(args.data_dir)
    data = storage.load(args.data_dir)
    emit("Seeded %d items into %s" % (len(data["items"]), storage.data_path(args.data_dir)))


def cmd_list(args):
    data = storage.load(args.data_dir)
    available = [item for item in data["items"] if item["status"] == "available"]
    if not available:
        emit("No items are currently available.")
        return
    emit("Available items (%d):" % len(available))
    for item in available:
        emit("  %-8s %-12s %s" % (item["id"], item["category"], item["name"]))


def cmd_borrow(args):
    require_member(args)
    data = storage.load(args.data_dir)
    item = storage.find_item(data, args.item)
    if item is None:
        raise SystemExit("error: unknown item %r" % args.item)
    if item["status"] == "maintenance":
        raise SystemExit("error: item %s is under maintenance" % args.item)
    if item["status"] == "on_loan":
        raise SystemExit("error: item %s is already on loan" % args.item)
    active = storage.active_loans_for(data, args.member)
    if len(active) >= 2:
        raise SystemExit(
            "error: %s already holds %d items (max 2)" % (args.member, len(active))
        )
    borrowed_on = today() if not args.today else parse_date(args.today)
    due = borrowed_on + timedelta(days=LOAN_DAYS)
    loan = {
        "item": item["id"],
        "member": args.member,
        "borrowed_on": borrowed_on.isoformat(),
        "due_date": due.isoformat(),
        "returned": False,
    }
    data["loans"].append(loan)
    item["status"] = "on_loan"
    storage.save(args.data_dir, data)
    emit("Borrowed %s by %s; due %s" % (item["id"], args.member, due.isoformat()))


def cmd_myloans(args):
    require_member(args)
    data = storage.load(args.data_dir)
    as_of = parse_date(args.today) if args.today else today()
    loans = storage.active_loans_for(data, args.member)
    if not loans:
        emit("%s has no active loans." % args.member)
        return
    emit("%s active loans (%d/2):" % (args.member, len(loans)))
    for loan in loans:
        info = refresh_overdue(loan, as_of)
        flag = " OVERDUE" if info["overdue"] else ""
        emit("  %-8s due %s%s" % (loan["item"], loan["due_date"], flag))


def cmd_outstanding(args):
    require_manager(args)
    data = storage.load(args.data_dir)
    as_of = parse_date(args.today) if args.today else today()
    loans = [l for l in data["loans"] if not l.get("returned")]
    if not loans:
        emit("No outstanding loans.")
        return
    emit("Outstanding loans (%d):" % len(loans))
    emit("  %-8s %-8s %-10s %-10s %s" % ("ITEM", "MEMBER", "BORROWED", "DUE", "OVERDUE"))
    for loan in loans:
        info = refresh_overdue(loan, as_of)
        emit(
            "  %-8s %-8s %-10s %-10s %s"
            % (
                loan["item"],
                loan["member"],
                loan["borrowed_on"],
                loan["due_date"],
                "yes" if info["overdue"] else "no",
            )
        )


def cmd_return(args):
    require_manager(args)
    data = storage.load(args.data_dir)
    loan = storage.active_loan_for_item(data, args.item)
    if loan is None:
        raise SystemExit("error: item %s has no active loan" % args.item)
    item = storage.find_item(data, args.item)
    loan["returned"] = True
    loan["returned_on"] = (parse_date(args.today) if args.today else today()).isoformat()
    if item is not None:
        item["status"] = "available"
    storage.save(args.data_dir, data)
    emit("Returned %s by %s; item is available again" % (args.item, loan["member"]))


def cmd_maintenance(args):
    require_manager(args)
    if args.on == args.off:
        raise SystemExit("error: pass exactly one of --on or --off")
    data = storage.load(args.data_dir)
    item = storage.find_item(data, args.item)
    if item is None:
        raise SystemExit("error: unknown item %r" % args.item)
    if args.on:
        if item["status"] == "on_loan":
            raise SystemExit("error: cannot mark %s under maintenance while on loan" % args.item)
        item["status"] = "maintenance"
        msg = "Item %s is now under maintenance (cannot be borrowed)" % args.item
    else:
        if item["status"] == "maintenance":
            item["status"] = "available"
            msg = "Maintenance cleared for %s; item is available" % args.item
        else:
            msg = "Item %s was not under maintenance; unchanged" % args.item
    storage.save(args.data_dir, data)
    emit(msg)


def cmd_users(args):
    data = storage.load(args.data_dir)
    members = sorted({loan["member"] for loan in data["loans"]})
    known = ["alice", "bob", "carol"]
    for member in known + [m for m in members if m not in known]:
        count = len(storage.active_loans_for(data, member))
        emit("  %-8s %d/2 active loans" % (member, count))


def build_parser():
    parser = argparse.ArgumentParser(description="Student society equipment lending CLI")
    parser.add_argument("--data-dir", default=DEFAULT_DATA_DIR, help="directory holding data.json")
    parser.add_argument("--role", choices=["member", "manager"], default="member")
    parser.add_argument("--pin", default=None, help="manager PIN (default %s)" % MANAGER_PIN)
    parser.add_argument("--today", default=None, help="override today's date (ISO, for tests)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("seed", help="reset data.json with the 10 mock items")
    sub.add_parser("list", help="list available items")
    sub.add_parser("users", help="list members and their active loan counts")

    p = sub.add_parser("borrow", help="borrow an available item for 7 days")
    p.add_argument("--member", required=True)
    p.add_argument("--item", required=True)

    p = sub.add_parser("myloans", help="show a member's active loans")
    p.add_argument("--member", required=True)

    sub.add_parser("outstanding", help="manager: list all outstanding loans")

    p = sub.add_parser("return", help="manager: record a return")
    p.add_argument("--item", required=True)

    p = sub.add_parser("maintenance", help="manager: set or clear maintenance")
    p.add_argument("--item", required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--on", action="store_true")
    g.add_argument("--off", action="store_true")
    return parser


COMMANDS = {
    "seed": cmd_seed,
    "list": cmd_list,
    "borrow": cmd_borrow,
    "myloans": cmd_myloans,
    "outstanding": cmd_outstanding,
    "return": cmd_return,
    "maintenance": cmd_maintenance,
    "users": cmd_users,
}


def main(argv=None):
    args = build_parser().parse_args(argv)
    COMMANDS[args.command](args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
