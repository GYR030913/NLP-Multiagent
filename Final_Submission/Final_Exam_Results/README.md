# Final-exam run result

This tracked directory is the sole final-exam run record retained on the
`codex/final-benchmark` branch. It preserves the optimized run from
`runtime/final_002` independently of the ignored local runtime directory.
Earlier local pilot attempts were development work and are not part of this
final record or its aggregate.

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

The instructor catalog contains ten final packages. Only package 10 was
supplied and run. `final_exam_metrics.json` reports one accepted task out of
ten expected packages (10%); the other nine are explicitly
`package_unavailable`. The attempted-task success rate for supplied packages
is 100% (1/1). These are harness acceptance measurements, not instructor
quality scores.

The earlier six-task mid-test benchmark remains a separate cohort and is not
mixed into this denominator.
