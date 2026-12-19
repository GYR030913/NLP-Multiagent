# Real captured test output (as of 2026-12-18)

All commands were run inside the offline sandbox with Python 3 standard library only.
No network access, no third-party packages.

## 1. `python3 -m unittest discover -s tests -v`

Exit code: 0

```
test_accept_non_pending_refused (test_rules.TestAcceptReject.test_accept_non_pending_refused) ... ok
test_accept_sets_returned_and_auto_rejects_others (test_rules.TestAcceptReject.test_accept_sets_returned_and_auto_rejects_others) ... ok
test_duplicate_acceptance_refused (test_rules.TestAcceptReject.test_duplicate_acceptance_refused) ... ok
test_reject_reverts_to_stored (test_rules.TestAcceptReject.test_reject_reverts_to_stored) ... ok
test_reject_with_remaining_pending_stays_claim_pending (test_rules.TestAcceptReject.test_reject_with_remaining_pending_stays_claim_pending) ... ok
test_second_pending_claim_after_accept_refused (test_rules.TestAcceptReject.test_second_pending_claim_after_accept_refused) ... ok
test_same_member_duplicate_rejected_no_conflict_spam (test_rules.TestConflict.test_same_member_duplicate_rejected_no_conflict_spam) ... ok
test_second_member_conflict_neither_decided (test_rules.TestConflict.test_second_member_conflict_neither_decided) ... ok
test_claim_nonexistent_item_and_claim (test_rules.TestDisposeAndIllegal.test_claim_nonexistent_item_and_claim) ... ok
test_claims_on_returned_and_disposed_refused (test_rules.TestDisposeAndIllegal.test_claims_on_returned_and_disposed_refused) ... ok
test_dispose_only_from_stored (test_rules.TestDisposeAndIllegal.test_dispose_only_from_stored) ... ok
test_seeded_pending_item_can_be_queried (test_rules.TestDisposeAndIllegal.test_seeded_pending_item_can_be_queried) ... ok
test_no_item_ever_has_more_than_one_accepted_claim (test_rules.TestInvariant.test_no_item_ever_has_more_than_one_accepted_claim) ... ok
test_all_four_statuses_represented (test_rules.TestSeed.test_all_four_statuses_represented) ... ok
test_bad_date_rejected (test_rules.TestSeed.test_bad_date_rejected) ... ok
test_exactly_10_items_and_fields (test_rules.TestSeed.test_exactly_10_items_and_fields) ... ok
test_seeding_is_idempotent (test_rules.TestSeed.test_seeding_is_idempotent) ... ok

----------------------------------------------------------------------
Ran 17 tests in 0.027s

OK
```

## 2. `python3 demo_persistence.py`

Exit code: 0

```
Temp DB: /tmp/lf-demo-7oso7nqa/demo.db
PASS: process 1 filed claims on LF-001 (alice, bob) and LF-002 (carol) and exited
PASS: process 2 (fresh interpreter) reopened the same DB file
PASS: claims, item statuses and conflicts read back identically after restart
PASS: item statuses persisted (LF-001=claim_pending, LF-002=claim_pending)
PASS: 4 claims persisted with states intact
PASS: conflict flag alice-vs-bob on LF-001 persisted for the organizer
PASS: third process ran CLI 'conflicts' and listed both members
ALL PERSISTENCE CHECKS PASSED
```

Note: the temp DB path is random per run; the PASS assertions are deterministic.

## Evidence event IDs

- Unit test run: task event seq 45 (code.run, exit code 0)
- Persistence demo run: task event seq 47 (code.run, exit code 0)
