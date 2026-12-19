# Final evaluation results

Evaluation date: 19 December 2026.

The assigned in-class question was Equipment Lending. The remaining nine
tasks are additional evaluations. Selected final artifacts are included
under deliverables/. See manifest.json for their original artifact IDs and
SHA-256 hashes, and status.json for task status when packaged.

## Software test evidence

The requester reran these tests from the formal deliveries in Docker
with networking disabled:

| Application | Passed tests | Test duration |
|---|---:|---:|
| Equipment Lending | 7 | 4.410 s |
| Reimbursement | 20 | 0.070 s |
| Workshop Registration | 16 | 0.141 s |
| Lost and Found | 17 | 0.011 s |

These results are transcribed from observed terminal output, not newly
generated raw logs. Test duration is not total multi-agent execution time.
Test code and run instructions accompany the applications.
Reimbursement requires the offline restoration step in RESTORE.md.

## Review findings and corrections

- Accessibility was accepted with a known imprecise entrance/lift-dependency
  sentence. Acceptance does not imply that every statement is correct.
- Retirement initially changed the withdrawal amount without confirmation
  and included an incorrect growth explanation. The selected revision
  preserves the original withdrawal goal in its main comparison.
- Reusable Cups required corrections to evidence scope, survey
  interpretation, and equality versus strictly lower emissions.
- Newsroom and investment outputs use supplied mock inputs only.
- Software authentication and concurrent-write limitations are documented
  in the individual deliveries.
- These evaluations do not prove that retained memory improves performance.

## Submission scope

Project source remains in the repository's existing source directories.
This folder contains evaluation deliverables and the above evidence summary.
The final PPT must be supplied separately.

Full dialogues and historical run state remain locally under
runtime/final_20261219/. They have not been included in this public bundle.
Teacher task packages, credentials, virtual environments and demonstration
databases are also excluded.
