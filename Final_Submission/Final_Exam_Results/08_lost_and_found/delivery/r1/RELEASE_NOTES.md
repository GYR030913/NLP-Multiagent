# Lost-and-Found Log — Release Notes v1.0.0

**Release date:** 2026-12-18
**Version:** 1.0.0
**Status:** Released (QA review t3 passed)

---

## What you need to run the app

| Artifact ID | File | Purpose |
|---|---|---|
| **a1** | `lostfound/db.py` | SQLite schema, seed data, connection helpers |
| **a2** | `lostfound/service.py` | Domain rules (claims, conflicts, accept/reject, dispose) |
| **a3** | `lostfound/cli.py` | Interactive menu + subcommands |
| **a4** | `tests/test_rules.py` | unittest suite (stdlib only) |
| **a5** | `lostfound/__init__.py` | Package marker |
| **a6** | `lostfound/__main__.py` | Enables `python3 -m lostfound` |
| a7 | `demo_persistence.py` | Multi-process restart persistence demo |
| a8 | `README.md` | Full instructions and seed catalogue |
| a9 | `TEST_OUTPUT.md` | Captured test/CLI evidence |

**Minimum set to run the app: a1 + a2 + a3 + a5 + a6** (imported into matching paths `lostfound/db.py`, `lostfound/service.py`, `lostfound/cli.py`, `lostfound/__init__.py`, `lostfound/__main__.py`). Add a4 to run the test suite, a9 for rule evidence, a7 for the persistence demo.

---

## Environment requirements

- **Python 3.8 or newer** — standard library only (uses `sqlite3`).
- **No network access required. No third-party packages.**
- Verification: AST audit of every source file reported `NONSTDLIB_TOTAL 0 []`; network-token scan found none of socket, urllib, http.client, httplib, requests, ftplib, telnetlib, smtplib, xmlrpc, ssl, asyncio, aiohttp, websocket.
- Records persist in a single SQLite file that survives restarts.

---

## Run commands

From the directory containing the `lostfound/` package:

```bash
# Help / available commands
python3 -m lostfound --help

# Interactive menu (no subcommand)
python3 -m lostfound

# Non-interactive subcommands
python3 -m lostfound report
python3 -m lostfound claim --item LF-001 --member alice
python3 -m lostfound claim --item LF-001 --member bob     # flags a conflict
python3 -m lostfound status --claim 2
python3 -m lostfound status --member alice
python3 -m lostfound conflicts
python3 -m lostfound accept --claim 2
python3 -m lostfound reject --claim 3
python3 -m lostfound dispose --item LF-004
```

### Database location

- Default: `./lostfound.db` in the current working directory.
- Override per command: `--db PATH`, e.g. `python3 -m lostfound --db /tmp/society.db report`.
- Override via environment variable: `export LOSTFOUND_DB=/tmp/society.db` (the `--db` flag takes precedence).

### Running the tests / demo

```bash
python3 -m unittest discover -s tests -v   # 17 tests
python3 demo_persistence.py                # true multi-process restart check
```

---

## Rule-to-evidence map

Full captured evidence is in **TEST_OUTPUT.md (artifact a9)**. Release verification on 2026-12-18 (clean-copy run) reproduced:

| Rule | Verified behaviour | Automated test |
|---|---|---|
| 1. Member claim + state query | Claim on stored item -> pending, item -> claim_pending; query by claim id / member | `test_seeded_pending_item_can_be_queried`, claim happy-path tests |
| 2. Second-member conflict | Second different-member claim stays pending, item stays claim_pending, `conflicts` lists both | `test_second_member_conflict_neither_decided` |
| 3. Accept / reject, one accepted max | Accept -> returned + other pending auto-rejected; duplicate/non-pending accept refused (exit 2); invariant no item >1 accepted | `test_accept_sets_returned_and_auto_rejects_others`, `test_duplicate_acceptance_refused`, `test_accept_non_pending_refused`, `test_no_item_ever_has_more_than_one_accepted_claim` |
| 4. Dispose only from stored | Dispose stored -> disposed; returned/disposed refuse new claims (exit 2) | `test_dispose_only_from_stored`, `test_claims_on_returned_and_disposed_refused` |
| Persistence | Fresh subprocess reopens same DB and reads back identical claims/statuses/conflicts | `demo_persistence.py` (run separately) |

Release-manager verification (this workspace, 2026-12-18):
- SHA-256 of all 9 imported files matched their published checksums (`ALL_MATCH True`, evidence seq 147).
- `python3 -m unittest discover -s tests -v`: exit 0, `Ran 17 tests ... OK` (seq 149); reproduced in a clean copy: exit 0, 17 tests OK (seq 155).
- CLI smoke from a clean copy with a temp `--db` (seq 155): `--help` exit 0, `report` exit 0, `claim alice` exit 0, `claim bob` exit 0 (conflict flagged), `conflicts` exit 0, `accept` exit 0 (item returned, other claim auto-rejected), second `accept` exit 2 (refused), `dispose LF-004` exit 0, `claim` on disposed LF-004 exit 2 (refused).
- AST stdlib audit: `NONSTDLIB_TOTAL 0 []`; network-token scan: none of socket, urllib, http.client, httplib, requests, ftplib, telnetlib, smtplib, xmlrpc, ssl, asyncio, aiohttp, websocket found (seq 153, seq 155).

---

## Known limitations

- **Single shared organizer role, no authentication.** Anyone running the CLI can accept, reject, dispose, or view conflicts. Suitable only for a trusted single-machine/society use.
- **Member names are case-sensitive** (`alice` and `Alice` are different members).
- **`created_at` timestamps are local time** of the machine running the command, not UTC.
- **Single-file SQLite DB with no concurrent multi-user service.** The app is a local CLI; concurrent writes from multiple simultaneous processes are not supported by design. Back up the `.db` file to preserve records; records persist across restarts.

---

## Reporting issues

This is a local, offline release with no telemetry and no external service. To report a problem, capture and share:
1. The exact command run and its full stdout/stderr, plus the exit code.
2. Your Python version (`python3 --version`) and OS.
3. Whether it reproduces against a fresh temp DB (`python3 -m lostfound --db /tmp/repro.db ...`).

Hand this bundle to the project release manager (release role, task t4) or the maintainers via your society's usual issue channel.
