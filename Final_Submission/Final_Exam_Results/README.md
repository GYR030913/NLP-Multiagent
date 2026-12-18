# Final-exam run results

This tracked directory preserves the final-exam run records retained on the
`codex/final-benchmark` branch. It contains one accepted formal run for each
supplied package, independently of the ignored local runtime directory.
Packages 08, 09, and 10 use separate groups with empty initial memory in
`runtime/final_002`; no group shares artifacts or memory with another.
Earlier local pilot attempts for package 10 were development work and are not
part of these final records or their aggregate.

## Package 08: Lost and Found Log

- Group: `final_08_lost_and_found`
- Run: `r1`
- Status: completed and accepted by the requester
- Implementation: offline Python 3 standard-library CLI using SQLite
- Work subtasks: 2/2 completed
- Model actions and calls: 112/360 and 112
- Provider-reported tokens: 2,349,082
- Elapsed run duration: 439.14 seconds
- Requester wait: 61.417 seconds
- Recorded requester decisions: one final acceptance
- Action errors / model errors: 3 recovered action errors / 0
- Fatal error: no
- Action budget exhausted: no

The accepted application contains five package source files, 17 standard-library
unit tests, README run instructions, captured test evidence, and release notes.
Requester-side clean reconstruction verified every published hash, 17/17 tests,
the three-process persistence demonstration, zero third-party or network
imports, and the complete claim/conflict/accept/reject/dispose CLI rule chain.

Minor packaging caveat: `artifacts/a7/demo_persistence.py` is preserved in the
complete export, but was not included in the root task's selected
`delivery/r1/delivery_manifest.json`. The README mentions that demo command.
The application itself, its unit tests, instructions, and rule evidence are
included and runnable; this is a convenience-packaging omission rather than a
rule, persistence, or security defect.

## Package 09: Reusable Cup Environmental Claim Fact-Check

- Group: `final_09_reusable_cups_fact_check`
- Run: `r1`
- Status: completed and accepted by the requester
- Verdict: **Misleading** under the stated five-point scale, for campus
  students as the intended readers
- Work subtasks: 2/2 completed
- Model actions and calls: 58/360 and 58
- Provider-reported tokens: 914,604
- Elapsed run duration: 227.737 seconds
- Requester wait: 11.746 seconds
- Recorded requester decisions: one final acceptance
- Action errors / model errors: 1 recovered metadata error / 0
- Fatal error: no
- Action budget exhausted: no

The accepted artifact is `factcheck_reusable_cups.md`. It contains the
400–500-word fact-check, compact comparison table, separate greenhouse-gas
and water/waste analysis, and 80–120-word social summary. The complete
platform export is under `09_reusable_cups_fact_check/`; its requester
decision is documented in `requester_interactions.md`. The single recovered
action error occurred in reviewer metadata before publication of the final
artifact and did not require rewriting the record.

## Package 10: Campus Clinic Cost Briefing

- Group: `final_10_clinic_cost_briefing`
- Run: `r1`
- Attempt condition: fresh group, empty agent memory, same package, model and
  task policy as the benchmark configuration
- Status: completed and accepted by the requester
- Work subtasks: 1/1 completed
- Model actions and calls: 42/360 and 42
- Provider-reported tokens: 423,625
- Elapsed run duration: 95.075 seconds
- Requester wait: 8.061 seconds
- Recorded requester decisions: one final acceptance
- `code.run`: 6 invocations, all successful
- Action errors / model errors: 0 / 0
- Fatal error: no
- Action budget exhausted: no

The final delivered files are:

- `briefing.md`
- `fees.md`
- `social.md`

The complete platform export is under `10_clinic_cost_briefing/`.
`delivery/r1/delivery_manifest.json` identifies the accepted immutable
artifacts and SHA256 hashes. `dialogue.md`, `dialogue.jsonl`, and `state.json`
preserve the execution trace; `metrics.json` preserves the run measurements.

The run's single requester decision is documented in
[`10_clinic_cost_briefing/requester_interactions.md`](10_clinic_cost_briefing/requester_interactions.md).
It is recorded through the platform's `human_answer` channel and approved the
final delivery after direct inspection of the produced files.

## Batch status

The instructor catalog contains ten final packages. Packages 08, 09, and 10
have been supplied and run. `final_exam_metrics.json` reports three accepted
tasks out of ten expected packages (30%); the other seven are explicitly
`package_unavailable`. The attempted-task success rate for supplied packages
is 100% (3/3). Across these three formal runs, the recorded totals are 212
model calls, 3,687,311 reported tokens, and 761.952 seconds of summed run
duration. These are harness acceptance measurements, not instructor quality
scores.

The earlier six-task mid-test benchmark remains a separate cohort and is not
mixed into this denominator.
