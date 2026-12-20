# Optional Evaluation Questions

Evaluation date: 19 December 2026.

The assigned in-class question was Equipment Lending. The remaining nine
tasks are additional evaluations. Selected final artifacts are included
under deliverables/. See manifest.json for their original artifact IDs and
SHA-256 hashes, and status.json for task status when packaged.

## Task index

All ten root tasks are recorded as `completed` in [status.json](status.json).
This records completion after review and human acceptance, not a perfect-answer score.
The bundle contains 27 selected artifacts; older rejected versions are not final deliverables.

| Task | Deliverables | Verification available |
|---|---|---|
| 01 Equipment Lending (assigned in-class question) | [App, instructions and tests](deliverables/equipment/README.md) | 7 tests rerun in offline Docker |
| 02 Reimbursement Claims | [Restore and run instructions](deliverables/reimbursement/RESTORE.md) | 20 tests rerun in offline Docker |
| 03 Campus Accessibility | [Article](deliverables/accessibility/final_article.md), [social summary](deliverables/accessibility/final_social.md), [review](deliverables/accessibility/revised_check.md) | Human accepted with a known wording limitation |
| 04 Student Hall Housing | [Fact-check](deliverables/housing/factcheck.md), [reader reply](deliverables/housing/reader_reply.md) | Source/number/word-count checks reported during review |
| 05 Portfolio Adjustment | [Proposal and tables](deliverables/portfolio/proposal.md), [risk review](deliverables/portfolio/risk_review.md) | Scenario arithmetic and fee reconciliation reviewed |
| 06 Retirement Withdrawals | [Revised report](deliverables/retirement/final_report.md), [review](deliverables/retirement/review_a9.md) | Revised four-case model independently checked |
| 07 Workshop Registration | [App, instructions and tests](deliverables/workshop/README.md) | 16 tests rerun in offline Docker |
| 08 Lost and Found | [App, instructions and tests](deliverables/lostfound/README.md) | 17 tests rerun in offline Docker |
| 09 Reusable Cups | [Revised fact-check, table and summary](deliverables/cups/final_reusable_cup_factcheck_v3.md), [review](deliverables/cups/recheck_review_a6.md) | Emissions thresholds and focused corrections reviewed |
| 10 Clinic Costs | [Briefing](deliverables/clinic/briefing.md), [fee table](deliverables/clinic/fee_table.md), [social post](deliverables/clinic/social_post.md) | Mock-only sourcing, coverage and word counts reviewed |

## Software test evidence

The requester reran these tests from the formal deliveries in Docker
with networking disabled:

| Application | Passed tests | Test duration |
|---|---:|---:|
| Equipment Lending | 7 | 4.410 s |
| Reimbursement | 20 | 0.070 s |
| Workshop Registration | 16 | 0.141 s |
| Lost and Found | 17 | 0.011 s |

Across these four software suites, 60 tests passed. The six writing/analysis tasks
were evaluated through review and human acceptance, not these software test suites.

These results are transcribed from observed terminal output, not newly
generated raw logs. Test duration is not total multi-agent execution time.
Test code and run instructions accompany the applications.
Reimbursement requires the offline restoration step in RESTORE.md.

### Reproduce the assigned equipment test in offline Docker

From the repository root, with Docker Desktop running and the local sandbox image
already built, use PowerShell:

```powershell
$equipmentSource = (Resolve-Path 'evaluation/optional_evaluation_questions/deliverables/equipment').Path
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --user 65534:65534 --memory 512m --cpus 1 --pids-limit 128 --tmpfs /tmp:rw,nosuid,size=128m --mount "type=bind,source=$equipmentSource,target=/workspace,readonly" --workdir /workspace campus-collab-sandbox:local python -B -m unittest discover -s tests -v
```

Image build instructions are in the [project README](../../README.md).
Building an image can require network access; the command above runs the tests
with container networking disabled. Expected test count: 7, with an OK result.
Keep the actual new output if rerunning; elapsed seconds may differ.
These checks exercise availability, seven-day loans, the two-item limit, returns,
overdue reporting, maintenance and persistence.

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
The final PPT must be supplied separately. The source baseline for these runs was
commit `e1ddc84806df5d0d6f29349f5360063a3cb447af`; the selected artifacts were
published in commit `972895f`. Later documentation changes do not constitute new runs.
Total model actions, tokens, cost and end-to-end runtime are not aggregated in
this public bundle, and they must not be inferred from test durations. The
companion results report separately presents project-internal run accounting
supplied by the run operator. Those figures are not regenerated by this bundle,
and its active-time aggregate is explicitly scoped as an observed subtotal
because Task 6 excludes later rework and some failed requests lack durations.

Full dialogues and historical run state remain locally under
runtime/final_20261219/. They have not been included in this public bundle.
Teacher task packages, credentials, virtual environments and demonstration
databases are also excluded.
