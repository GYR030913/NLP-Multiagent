# Workshop Registration System (offline, Python 3 standard library only)

A small local command-line application for a student society to manage workshop
registrations: confirmed places, FIFO waiting lists, automatic promotion on
cancellation, and organizer check-in. No network, no third-party packages.

## Requirements

* Python 3.8+ (standard library only). Nothing to download or install.

## Run

From the project directory:

```bash
python3 app.py
```

Optional data-file override (useful for tests or separate databases):

```bash
python3 app.py --data /tmp/workshops.json
```

## Test

From the project directory:

```bash
python3 -m unittest discover -v
```

Expected: `Ran 16 tests ... OK` (all rules covered, including a subprocess CLI
test and a restart-persistence test).

## Data file location

* Default: `data.json` in the same directory as `app.py`
  (e.g. `<project>/data.json`).
* Override: pass `--data PATH` on the command line.
* The file is created and seeded automatically on first run and rewritten
after every change (registrations, cancellations, promotions, check-ins).
  Writes are atomic (temp file + `os.replace`) so a crash cannot leave a
  half-written file.
* To reset the app, stop it and delete the data file; the next run re-seeds it.

## Seed sessions (first run)

| ID | Title | Capacity | Confirmed at seed | State |
|----|-------|----------|-------------------|-------|
| S1 | Python Basics | 3 | 0 | open |
| S2 | Git Workshop | 2 | 2 (`alice`, `bob`) | **FULL** |
| S3 | Public Speaking | 4 | 0 | open |

Exactly three sessions are seeded. S2 is full at startup so waiting-list and
promotion behaviour can be demonstrated immediately.

## Member usage walkthrough

1. Start `python3 app.py` and choose `1) Member`.
2. Enter a member name/ID (e.g. `dana`) — this is the identity used for all
   registrations; there is no password.
3. `1) List sessions` shows each session's description, capacity, confirmed
   count, waiting count, spaces left and (if registered) your status.
4. `2) Register for a session`: choose a session id. You get
   `status CONFIRMED` if there is space, or `status WAITING (position N)` if
   the session is full. Registering twice for the same session is rejected
   with an error and does not change any counts or waiting order.
5. `3) Cancel a registration`: cancels your confirmed or waiting place. If you
   held a confirmed place and somebody is waiting, the earliest waiting member
   is promoted automatically and the promotion is printed.
6. `4) My registrations` lists every registration with an explicit
   `CONFIRMED` or `WAITING` status.

## Organizer usage walkthrough

1. Start `python3 app.py` and choose `2) Organizer`.
2. `1) View ...` prints, for every session, the confirmed participant list
   with per-person check-in state (`CHECKED IN` / `not checked in`) and the
   ordered waiting list.
3. `2) Check a participant in`: enter the session id and member name. Only
   confirmed participants can be checked in; waiting-list members and unknown
   names are rejected with a clear error. Checking in twice is harmless and
   reported as `already checked in`.

## Assumptions

* Check-in is allowed only for **confirmed** participants; waiting-list members
  cannot check in until promoted.
* Promotion order is **registration order** (FIFO): the earliest waiting member
  is promoted when a confirmed place frees up.
* The organizer menu is an **unauthenticated local role** (anyone at the
  terminal can open it). Suitable for a trusted society laptop, not a
  multi-user server.
* A member is identified by the exact name/ID string they type; names are
  case-sensitive and should be entered consistently. Empty names are rejected.
* Cancelling a waiting-list place simply removes that person and does not
  trigger promotion (nobody gave up a confirmed place).
* Cancelling a confirmed participant who was checked in also removes the
  check-in record so lists stay consistent.
