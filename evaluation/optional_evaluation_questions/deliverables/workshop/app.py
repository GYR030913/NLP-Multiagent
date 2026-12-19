#!/usr/bin/env python3
"""Offline workshop registration system (standard library only).

Run:  python3 app.py [--data PATH]
Data: data.json next to this file by default; override with --data PATH.

Roles:
  * Member flow: identify by name/ID, list sessions, register, cancel, view
    registrations with explicit CONFIRMED / WAITING status.
  * Organizer flow (unauthenticated local role): view confirmed participants
    with check-in state and ordered waiting lists; check confirmed members in.

Rules:
  * Duplicate (member, session) registration rejected; counts unaffected.
  * Full session -> member appended to FIFO waiting list.
  * Confirmed member cancels -> earliest waiting member promoted to CONFIRMED.
  * Check-in only allowed for confirmed, known participants.
"""

import argparse
import json
import os
import sys
import tempfile

# Public status labels -------------------------------------------------------
CONFIRMED = "CONFIRMED"
WAITING = "WAITING"

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA_FILE = os.path.join(APP_DIR, "data.json")
DATA_VERSION = 1


class AppError(Exception):
    """Domain error with a user-facing message."""


# Seed definitions -----------------------------------------------------------
def seed_data():
    """Return the initial data structure: exactly three sessions.

    S2 is full at seed time: capacity 2 with two confirmed members and no
    waiting list.  S1 cap 3 and S3 cap 4 start empty.
    """
    return {
        "version": DATA_VERSION,
        "sessions": [
            {
                "id": "S1",
                "title": "Python Basics",
                "description": "Hands-on intro to Python syntax and scripts.",
                "capacity": 3,
                "confirmed": [],
                "waiting": [],
                "checked_in": [],
            },
            {
                "id": "S2",
                "title": "Git Workshop",
                "description": "Version control essentials (seeded FULL).",
                "capacity": 2,
                "confirmed": ["alice", "bob"],
                "waiting": [],
                "checked_in": [],
            },
            {
                "id": "S3",
                "title": "Public Speaking",
                "description": "Confidence and delivery practice.",
                "capacity": 4,
                "confirmed": [],
                "waiting": [],
                "checked_in": [],
            },
        ],
    }


class App:
    """Workshop registration domain model with JSON persistence."""

    def __init__(self, data_path=None):
        self.data_path = os.path.abspath(data_path) if data_path else DEFAULT_DATA_FILE
        self.data = None
        self.load()

    # ---- persistence ------------------------------------------------------
    def load(self):
        """Load data from disk; seed and save if the file is missing/empty."""
        if os.path.exists(self.data_path) and os.path.getsize(self.data_path) > 0:
            with open(self.data_path, "r", encoding="utf-8") as fh:
                try:
                    self.data = json.load(fh)
                except json.JSONDecodeError as exc:
                    raise AppError(
                        "Data file %s is not valid JSON: %s" % (self.data_path, exc)
                    )
            self._normalise()
        else:
            self.data = seed_data()
            self.save()

    def save(self):
        """Atomically write the data file (temp file + replace)."""
        directory = os.path.dirname(self.data_path) or "."
        os.makedirs(directory, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=directory, prefix=".data-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self.data, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
            os.replace(tmp, self.data_path)
        except Exception:
            if os.path.exists(tmp):
                os.remove(tmp)
            raise

    def _normalise(self):
        """Defensive defaults so partially written/hand-edited files load."""
        if not isinstance(self.data, dict) or "sessions" not in self.data:
            raise AppError("Data file %s has an unexpected structure." % self.data_path)
        for session in self.data["sessions"]:
            session.setdefault("confirmed", [])
            session.setdefault("waiting", [])
            session.setdefault("checked_in", [])
            session.setdefault("description", "")
            session["confirmed"] = list(session["confirmed"])
            session["waiting"] = list(session["waiting"])
            session["checked_in"] = list(session["checked_in"])

    # ---- lookups ----------------------------------------------------------
    @property
    def sessions(self):
        return self.data["sessions"]

    def get_session(self, session_id):
        for session in self.sessions:
            if session["id"].lower() == str(session_id).strip().lower():
                return session
        raise AppError("Unknown session: %s" % session_id)

    @staticmethod
    def _clean_member(member):
        member = (member or "").strip()
        if not member:
            raise AppError("Member name/ID must not be empty.")
        return member

    # ---- queries ----------------------------------------------------------
    def list_sessions(self):
        """Return display rows: id, title, description, capacity, confirmed, space_left."""
        rows = []
        for s in self.sessions:
            rows.append({
                "id": s["id"],
                "title": s["title"],
                "description": s.get("description", ""),
                "capacity": s["capacity"],
                "confirmed": len(s["confirmed"]),
                "waiting": len(s["waiting"]),
                "space_left": max(0, s["capacity"] - len(s["confirmed"])),
                "full": len(s["confirmed"]) >= s["capacity"],
            })
        return rows

    def status_for(self, member, session_id):
        """Return CONFIRMED, WAITING or None for a (member, session) pair."""
        member = self._clean_member(member)
        session = self.get_session(session_id)
        if member in session["confirmed"]:
            return CONFIRMED
        if member in session["waiting"]:
            return WAITING
        return None

    def my_registrations(self, member):
        """Return [{session_id, title, status, checked_in}] for one member."""
        member = self._clean_member(member)
        out = []
        for s in self.sessions:
            if member in s["confirmed"]:
                out.append({
                    "session_id": s["id"],
                    "title": s["title"],
                    "status": CONFIRMED,
                    "checked_in": member in s["checked_in"],
                })
            elif member in s["waiting"]:
                out.append({
                    "session_id": s["id"],
                    "title": s["title"],
                    "status": WAITING,
                    "checked_in": False,
                })
        return out

    # ---- member actions ---------------------------------------------------
    def register(self, member, session_id):
        """Register a member. Returns dict with status CONFIRMED or WAITING.

        Raises AppError for duplicates (counts/order untouched).
        """
        member = self._clean_member(member)
        session = self.get_session(session_id)
        if member in session["confirmed"] or member in session["waiting"]:
            raise AppError(
                "%s is already registered for %s (%s). Duplicate rejected."
                % (member, session["id"], self.status_for(member, session["id"]))
            )
        if len(session["confirmed"]) < session["capacity"]:
            session["confirmed"].append(member)
            status = CONFIRMED
            position = None
        else:
            session["waiting"].append(member)
            status = WAITING
            position = len(session["waiting"])
        self.save()
        return {
            "member": member,
            "session_id": session["id"],
            "status": status,
            "waiting_position": position,
        }

    def cancel(self, member, session_id):
        """Cancel a registration. Promotes earliest waiting member if confirmed.

        Returns dict: status (cancelled status), promoted (member or None).
        """
        member = self._clean_member(member)
        session = self.get_session(session_id)
        promoted = None
        if member in session["confirmed"]:
            session["confirmed"].remove(member)
            if member in session["checked_in"]:
                session["checked_in"].remove(member)
            cancelled_status = CONFIRMED
            if session["waiting"]:
                promoted = session["waiting"].pop(0)
                session["confirmed"].append(promoted)
        elif member in session["waiting"]:
            session["waiting"].remove(member)
            cancelled_status = WAITING
        else:
            raise AppError("%s is not registered for %s." % (member, session["id"]))
        self.save()
        return {
            "member": member,
            "session_id": session["id"],
            "status": cancelled_status,
            "promoted": promoted,
        }

    # ---- organizer actions ------------------------------------------------
    def organizer_view(self, session_id):
        """Return confirmed [{member, checked_in}] and ordered waiting list."""
        session = self.get_session(session_id)
        return {
            "id": session["id"],
            "title": session["title"],
            "capacity": session["capacity"],
            "confirmed": [
                {"member": m, "checked_in": m in session["checked_in"]}
                for m in session["confirmed"]
            ],
            "waiting": list(session["waiting"]),
        }

    def check_in(self, member, session_id):
        """Check a confirmed participant in. Rejects waiting/unknown members."""
        member = self._clean_member(member)
        session = self.get_session(session_id)
        if member in session["waiting"]:
            raise AppError(
                "%s is on the waiting list for %s and cannot check in until confirmed."
                % (member, session["id"])
            )
        if member not in session["confirmed"]:
            raise AppError(
                "%s is not a confirmed participant of %s; check-in rejected."
                % (member, session["id"])
            )
        if member in session["checked_in"]:
            return {"member": member, "session_id": session["id"], "checked_in": True,
                    "already": True}
        session["checked_in"].append(member)
        self.save()
        return {"member": member, "session_id": session["id"], "checked_in": True,
                "already": False}


# CLI ------------------------------------------------------------------------
def _print(msg=""):
    print(msg)


def show_sessions(app, member=None):
    _print("\nSessions:")
    _print("-" * 78)
    for row in app.list_sessions():
        state = "FULL" if row["full"] else "%d space(s) left" % row["space_left"]
        _print("%s — %s" % (row["id"], row["title"]))
        _print("   %s" % row["description"])
        _print("   capacity=%d confirmed=%d waiting=%d  [%s]"
               % (row["capacity"], row["confirmed"], row["waiting"], state))
        if member:
            status = app.status_for(member, row["id"])
            if status:
                _print("   your status: %s" % status)
    _print("-" * 78)


def member_menu(app):
    member = input("Enter your member name/ID: ").strip()
    if not member:
        _print("A member name/ID is required.")
        return
    while True:
        _print("\nMember menu — %s" % member)
        _print("  1) List sessions")
        _print("  2) Register for a session")
        _print("  3) Cancel a registration")
        _print("  4) My registrations")
        _print("  0) Back to main menu")
        choice = input("Choice: ").strip()
        try:
            if choice == "1":
                show_sessions(app, member)
            elif choice == "2":
                show_sessions(app, member)
                sid = input("Session id to register: ").strip()
                result = app.register(member, sid)
                if result["status"] == CONFIRMED:
                    _print("Registered: %s — status CONFIRMED." % result["session_id"])
                else:
                    _print("Session full. Added to waiting list — status WAITING "
                           "(position %d)." % result["waiting_position"])
            elif choice == "3":
                sid = input("Session id to cancel: ").strip()
                result = app.cancel(member, sid)
                _print("Cancelled %s registration for %s."
                       % (result["status"], result["session_id"]))
                if result["promoted"]:
                    _print("Promotion: %s was moved from WAITING to CONFIRMED."
                           % result["promoted"])
            elif choice == "4":
                regs = app.my_registrations(member)
                if not regs:
                    _print("No registrations.")
                for r in regs:
                    extra = " (checked in)" if r["checked_in"] else ""
                    _print("%s — %s: %s%s"
                           % (r["session_id"], r["title"], r["status"], extra))
            elif choice == "0":
                return
            else:
                _print("Unknown choice.")
        except AppError as exc:
            _print("Error: %s" % exc)


def organizer_menu(app):
    while True:
        _print("\nOrganizer menu")
        _print("  1) View a session (participants, waiting list, check-in state)")
        _print("  2) Check a participant in")
        _print("  0) Back to main menu")
        choice = input("Choice: ").strip()
        try:
            if choice == "1":
                for row in app.list_sessions():
                    view = app.organizer_view(row["id"])
                    _print("\n%s — %s (capacity %d)" % (view["id"], view["title"], view["capacity"]))
                    _print("  Confirmed participants:")
                    if not view["confirmed"]:
                        _print("    (none)")
                    for p in view["confirmed"]:
                        _print("    - %s  [%s]"
                               % (p["member"], "CHECKED IN" if p["checked_in"] else "not checked in"))
                    _print("  Waiting list (order):")
                    if not view["waiting"]:
                        _print("    (empty)")
                    for i, m in enumerate(view["waiting"], 1):
                        _print("    %d. %s" % (i, m))
            elif choice == "2":
                sid = input("Session id: ").strip()
                member = input("Member to check in: ").strip()
                result = app.check_in(member, sid)
                if result.get("already"):
                    _print("%s was already checked in." % member)
                else:
                    _print("%s checked in for %s." % (member, result["session_id"]))
            elif choice == "0":
                return
            else:
                _print("Unknown choice.")
        except AppError as exc:
            _print("Error: %s" % exc)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline workshop registration system")
    parser.add_argument("--data", default=None,
                        help="Path to JSON data file (default: data.json next to app.py)")
    args = parser.parse_args(argv)
    app = App(args.data)
    _print("Workshop registration system — data file: %s" % app.data_path)
    while True:
        _print("\nMain menu")
        _print("  1) Member")
        _print("  2) Organizer")
        _print("  0) Exit")
        choice = input("Choice: ").strip()
        if choice == "1":
            member_menu(app)
        elif choice == "2":
            organizer_menu(app)
        elif choice == "0":
            _print("Goodbye.")
            return 0
        else:
            _print("Unknown choice.")


if __name__ == "__main__":
    sys.exit(main())
