# Equipment Lending CLI (Python standard library only)

A small offline tool for a student society that lends cameras, microphones and
projectors. Members see what is available and borrow items for 7 days; the
manager lists outstanding/overdue loans, records returns and sets maintenance.

No internet, no third-party packages: only Python 3.8+ standard library.

## Files

| File | Purpose |
|---|---|
| `app.py` | Single argparse entry point for all commands |
| `storage.py` | JSON persistence (`data.json`) in a configurable data dir |
| `tests/test_app.py` | End-to-end unittest suite (drives the CLI via subprocess) |
| `README.md` | This document |

## Data location

All records live in `<data-dir>/data.json` (default data dir: `data`).
Pass `--data-dir PATH` to put it anywhere, e.g. a shared folder or a temp dir.
State survives restarts because every command re-reads the JSON file.

## Role assumptions

* **Member** – identified by `--member <id>`. Predefined members are
  `alice`, `bob`, `carol`; any other non-empty id (e.g. `dave`) is also accepted
  so the society can add people without code changes. A member may hold at most
  **2 active items** at a time.
* **Manager** – authenticated with `--role manager --pin 1234` (constant
  `MANAGER_PIN = "1234"` in `app.py`). Manager-only commands: `outstanding`,
  `return`, `maintenance`. Member-only commands: `borrow`, `myloans`.
  `list`, `seed`, `users` need no role.
* These are local role assumptions for a small trusted society, not real
  security: the PIN is a constant in source and member ids are self-declared.

## Offline run instructions

From the directory containing `app.py` (no installation step):

```bash
# 1. create the 10 mock items
python3 app.py seed

# 2. member view: what is available
python3 app.py list

# 3. borrow an item (7-day loan, due date = today + 7)
python3 app.py borrow --member alice --item CAM-01

# 4. a member's active loans
python3 app.py myloans --member alice

# 5. manager: all outstanding loans incl. overdue flag
python3 app.py --role manager --pin 1234 outstanding

# 6. manager: record a return (item becomes available again)
python3 app.py --role manager --pin 1234 return --item CAM-01

# 7. manager: maintenance on / off
python3 app.py --role manager --pin 1234 maintenance --item PROJ-01 --on
python3 app.py --role manager --pin 1234 maintenance --item PROJ-01 --off

# optional: member loan counts
python3 app.py users

# use a custom data dir (records persist there across restarts)
python3 app.py --data-dir /tmp/lending seed
```

Global options (before the subcommand): `--data-dir`, `--role {member,manager}`,
`--pin`, `--today YYYY-MM-DD` (test/back-dating hook to pin "today").

Exit codes: `0` on success, non-zero with a message on stderr when a rule is
violated (unknown item, item on loan, item under maintenance, third loan,
wrong role/PIN, returning a non-loaned item).

## The 10 mock items

`CAM-01`..`CAM-04` (camera), `MIC-01`..`MIC-03` (mic), `PROJ-01`..`PROJ-03`
(projector). Unique IDs; each has `category`, `name` and a `status` of
`available`, `on_loan` or `maintenance`. `seed` resets to all `available`.

## Rules

1. Member lists available items and borrows an available item for 7 days
   (due date = borrow date + 7 days, ISO `YYYY-MM-DD`).
2. Member holds at most 2 active items; a returned item no longer counts.
3. Manager lists outstanding loans (borrower, item, due date, overdue flag)
   and records returns; a returned item becomes available.
4. Manager marks an item under maintenance; maintenance items are hidden from
   `list` and rejected on `borrow`; `--off` restores availability.
5. Records persist in `data.json` across application restarts.

## Rule-to-test mapping

Run the suite with:

```bash
python3 -m unittest discover -s tests -v
```

| Rule / requirement | Test method in `tests/test_app.py` |
|---|---|
| Seeds exactly 10 unique items with category + status | `test_seed_creates_exactly_10_unique_items` |
| Rule 1: list available + due date = borrow + 7 (ISO) + item leaves listing | `test_rule1_list_available_and_borrow_due_plus_7` |
| Rule 2: third active loan rejected; return frees a slot | `test_rule2_two_item_limit_and_return_frees_slot` |
| Rule 3: outstanding shows borrower/item/due/overdue; return makes item available | `test_rule3_outstanding_shows_fields_overdue_and_return_frees_item` |
| Rule 4: maintenance excludes from list, rejects borrow, `--off` restores | `test_rule4_maintenance_excludes_and_rejects_then_off_restores` |
| Manager-only guard on maintenance | `test_maintenance_rejected_for_non_manager` |
| Restart persistence across two separate subprocess invocations | `test_restart_persistence_two_separate_invocations` |

Every test invokes `app.py` in a real subprocess with a fresh temporary
`--data-dir`, so the tests exercise the same path a user does (including
process restart and JSON round-trips).

## Latest local test result

```
$ python3 -m unittest discover -s tests -v
Ran 7 tests in 4.467s

OK
```

## Known limitations

* No concurrency locking: two processes writing the same data dir at the same
  moment could race (single small file, atomic temp-file replace mitigates
  partial writes but not lost updates).
* `seed` is destructive: it resets items and loans.
* "Overdue" is computed at read time from `--today`/system date; the due date
  itself is the last on-time day (overdue only after it passes).
* Manager auth is a plain constant PIN; not suitable for untrusted networks.
