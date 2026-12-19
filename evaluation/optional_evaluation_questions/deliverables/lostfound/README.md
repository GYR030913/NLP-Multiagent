# Lost-and-Found Log (student society)

A tiny local lost-and-found tracker. Pure **Python 3 standard library** only:
no network access, no third-party packages, no external services.

## Files

| File | Purpose |
|------|---------|
| `lostfound.py` | Core module (`LostFound` class) + command-line interface |
| `test_lostfound.py` | Standard-library `unittest` suite (rules 1-4 + persistence) |
| `lostfound_data.json` | Data store, created automatically on first run next to `lostfound.py` |

## Run

```bash
# List all items
python lostfound.py list

# A member files a claim on a stored item
python lostfound.py claim LF-001 alice

# A member checks a claim's status (pending / accepted / rejected)
python lostfound.py status CLM-003

# Organizer: see claims flagged as conflicts
python lostfound.py --organizer conflicts

# Organizer: accept / reject a claim, or dispose a stored item
python lostfound.py --organizer accept CLM-003
python lostfound.py --organizer reject CLM-003
python lostfound.py --organizer dispose LF-002
```

Run `python lostfound.py --help` (or `<command> --help`) for the full list.
Use `--data /path/to/file.json` to point at a different data file.

## Test

```bash
python -m unittest -v test_lostfound
```

The suite must exit 0. It uses temporary data files, so it never touches
`lostfound_data.json`.

## Data model

**Item**: `id` (unique, e.g. `LF-001`), `category`, `date_found` (ISO
`yyyy-mm-dd`), `description`, `status` in `{stored, claim_pending, returned,
disposed}`. Exactly 10 mock items are seeded on first run; all four statuses
appear in the seed.

**Claim**: `claim_id` (unique), `item_id`, `member`, `status` in `{pending,
accepted, rejected}`, `created_at` (UTC ISO), `conflict` (bool), `decided_at`.

## Rules implemented

1. **File a claim** - only on a `stored` item. The claim becomes `pending`, the
   item moves to `claim_pending`, and `claim_status(claim_id)` returns
   `pending` / `accepted` / `rejected`.
2. **Conflicts** - if a *different* member claims an item that already has a
   pending claim, the new claim is still recorded as `pending` with
   `conflict = True`. It shows up in `list_conflicts()` / `conflicts` for the
   organizer. Nothing is decided automatically.
3. **Accept / reject (organizer)** - only `pending` claims can be decided.
   Accepting marks that claim `accepted`, rejects all other pending claims on
   the same item, and sets the item to `returned`. At most one accepted claim
   per item is enforced by a defensive check plus an assertion.
4. **Dispose (organizer)** - only allowed while the item is `stored`; sets it
   to `disposed`. Returned and disposed items refuse new claims with a clear
   error.

## Documented assumptions

- **Rejecting the last pending claim releases the item back to `stored`**, so
  other members may claim it again. If other pending claims remain, the item
  stays `claim_pending`.
- **Same-member re-claim**: if a member files a second claim on an item where
  they already have a pending claim, the existing pending claim is returned
  (no duplicate, no error, not treated as a conflict).
- **Organizer gating is a local trust flag, not real authentication.** The
  `--organizer` flag simply unlocks organizer commands on a single local
  machine. Anyone with shell access could pass it; there are no accounts,
  passwords or privilege separation.
- Writes are "atomic-ish": data is written to a temp file, flushed/fsynced,
  then `os.replace`d over the real file. This is safe for a single local user;
  it is not a multi-process database.
