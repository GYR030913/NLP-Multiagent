# Lost-and-Found Log (offline, Python 3 stdlib only)

A small local application for a student society lost-and-found. Items are stored in
a SQLite database that survives restarts. Members file claims and query their state;
the organizer reviews conflicts, accepts/rejects claims, and disposes items.

* Python 3 standard library only (`sqlite3`, `argparse`, `unittest`, ...).
* No network calls, no third-party packages.
* Records persist in a SQLite file (default `./lostfound.db`).

## Run

```
python3 -m lostfound --help                 # usage
python3 -m lostfound report                 # items + claims + conflicts
python3 -m lostfound interactive            # menu mode
python3 -m lostfound                        # same as interactive (no args)
python3 -m lostfound claim --item LF-001 --member alice --note "my earbuds"
python3 -m lostfound claim --item LF-001 --member bob      # flags a conflict
python3 -m lostfound status --claim 2
python3 -m lostfound status --member alice
python3 -m lostfound conflicts
python3 -m lostfound accept --claim 2
python3 -m lostfound reject --claim 3
python3 -m lostfound dispose --item LF-004
```

Database path: `--db PATH` wins, else env `LOSTFOUND_DB`, else `./lostfound.db`.
Example: `LOSTFOUND_DB=/tmp/demo.db python3 -m lostfound report`.
Errors are printed as `ERROR: ...` on stderr with exit code 2.

## Tests and persistence demo

```
python3 -m unittest discover -s tests -v
python3 demo_persistence.py
```

`demo_persistence.py` runs three separate Python processes against one temp DB:
process 1 mutates (claims + a two-member conflict) and exits, process 2 reopens the
same file and asserts the snapshot is identical, and process 3 lists conflicts via
the CLI. Real captured output is in `TEST_OUTPUT.md`.

## Assumptions

* One shared organizer role with no authentication (local single-user app).
* Members are identified by a free-text name; names are case-sensitive.
* "Conflict": a second *different* member claims an item that already has a pending
  claim. The new claim is still created as `pending` (nothing auto-decided) and a
  conflict row is inserted for the organizer. A same-member duplicate pending claim
  is refused and creates no conflict row.
* Accepting a claim is atomic in one transaction: that claim becomes `accepted`, all
  other pending claims on the item become `rejected`, the item becomes `returned`,
  and unresolved conflicts for the item are marked resolved.
* Rejecting the last pending claim reverts a `claim_pending` item to `stored`.
* Disposal is only allowed from `stored`.
* `created_at` timestamps are local time ISO strings (not part of any rule).

## Seed catalogue (exactly 10 mock items)

Every row has `is_mock = 1` and a description starting with `MOCK`. Seeding runs
only when the `items` table is empty (idempotent). LF-007 also gets one seeded
pending claim (`seed_charlie`) so the seeded `claim_pending` status is coherent.

| ID | Category | Date found | Status | Description |
|---|---|---|---|---|
| LF-001 | electronics | 2026-11-02 | stored | MOCK black wireless earbuds case |
| LF-002 | clothing | 2026-11-03 | stored | MOCK navy hoodie, size M |
| LF-003 | stationery | 2026-11-05 | stored | MOCK blue notebook with stickers |
| LF-004 | keys | 2026-11-06 | stored | MOCK keyring with two brass keys |
| LF-005 | bag | 2026-11-08 | stored | MOCK grey canvas tote bag |
| LF-006 | water bottle | 2026-11-09 | stored | MOCK steel water bottle 500ml |
| LF-007 | electronics | 2026-11-10 | claim_pending | MOCK USB-C charger with cable |
| LF-008 | clothing | 2026-11-12 | returned | MOCK red umbrella |
| LF-009 | stationery | 2026-11-13 | stored | MOCK green binder folder |
| LF-010 | bag | 2026-11-15 | disposed | MOCK small black wallet |

Counts: 6 stored, 1 claim_pending, 1 returned, 1 disposed — all four statuses present.

## Layout

```
lostfound/__init__.py
lostfound/__main__.py   # python3 -m lostfound entry point
lostfound/db.py         # schema, seed data, path resolution, connection
lostfound/service.py    # domain rules + invariant helper
lostfound/cli.py        # argparse subcommands + interactive menu
tests/test_rules.py     # 17 unittest cases
demo_persistence.py     # true multi-process restart demo
README.md
TEST_OUTPUT.md
```

## Rule-by-rule mapping

| Rule | Implementation | Tests |
|---|---|---|
| 1. Claim stored item, query state | `claim_item`, `get_claim`, `list_claims`; CLI `claim`/`status` | `TestClaimHappyPath` (claim inserts pending + item claim_pending; query by id and member) |
| 2. Second member conflict flagged, nothing auto-decided | `claim_item` inserts pending claim + `conflicts` row; `list_conflicts` joins both members | `TestConflict` (both pending, item claim_pending, one conflict row; same-member duplicate refused, no conflict) |
| 3. Accept/reject, max one accepted, accept sets returned | `accept_claim` one transaction, refuses re-accept and non-pending; `reject_claim` reverts to stored when last pending | `TestAcceptReject` (`test_accept_sets_returned_and_auto_rejects_others`, `test_duplicate_acceptance_refused`, `test_reject_reverts_to_stored`, ...) |
| 3b. At most one accepted claim invariant | `invariant_accepted_claims` + `run_edge_sequence` randomized stress | `TestInvariant.test_no_item_ever_has_more_than_one_accepted_claim` |
| 4. Dispose only stored; returned/disposed refuse claims | `dispose_item` status guard; `claim_item` refuses returned/disposed | `TestDisposeAndIllegal` |
| Persistence across restart | SQLite file; `demo_persistence.py` two real processes | demo output in `TEST_OUTPUT.md` |
| Illegal input | `parse_date`, `get_item`/`get_claim` raise `LostFoundError` | `TestSeed.test_bad_date_rejected`, `test_claim_nonexistent_item_and_claim` |
