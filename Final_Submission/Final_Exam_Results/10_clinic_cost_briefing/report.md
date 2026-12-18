# Performance report

Success is human-accepted delivery after peer review; this is not an official instructor score.

## Global metrics

| Metric | Value |
|---|---|
| Total runs | 1 |
| Completed runs | 1 |
| Overall goal completion rate | 100.0% |
| Total work subtasks | 1 |
| Completed work subtasks | 1 |
| Global subtask completion rate | 100.0% |
| Sum of run durations (seconds) | 95.075 |
| Average run duration (seconds) | 95.075 |
| Total human wait time (seconds) | 8.061 |

## Per-run details

| Run | Status | Success | Elapsed seconds | Human wait | Subtasks | Model calls | Actions | Budget exhausted |
|---|---|---|---|---|---|---|---|---|
| r1 | completed | True | 95.075 | 8.061 | 1/1 | 42 | 42/360 | False |

## Failures and review feedback

- Event 53: {"seq": 53, "time": "2026-12-18T17:24:30.266248+00:00", "kind": "review_result", "task": "t2", "reviewer": "fact_checker", "approved": true, "feedback": "All six criteria pass on independent inspection. briefing.md: leads with the 'What will I actually pay?' heading and title; every figure carries a (mock) label under a global 'not a published fee' caveat; coverage paragraph reproduces MOCK 2 verbatim in substance (full-time local/non-local auto-enrolled, 80% reimbursement of other medicines and lab tests, HKD 2,000/academic-year cap, 90-day claims, exchange students not enrolled and must hold own insurance). Conflict section quotes MOCK 3 ('Visiting the Health Service is free for students', 2023) against MOCK 1 2026-27 fees, explicitly flags and declines to resolve it, adds no invention. Headed section 'What you still cannot tell from these mock materials' covers at-cost prices, dental/physiotherapy (MOCK 4 'will be announced shortly'), part-time insurance status (MOCK 2 silent), and basic-vs-other boundary. fees.md: all 5 rows present, each marked MOCK, Source column MOCK 1 (rows 1-4) / MOCK 4 (row 5), dental/physiotherapy 'to be announced'. social.md: mock caveat present. Code.run (seq 51) confirms briefing 459 total / 406 no-heading and social 111 / 106 — both in range on either measure. No web use, no outside facts, no invented quotes observed. Limitation: figures remain illustrative mocks, not published fees.", "checks": [{"criterion": "briefing.md published as .md artifact of 400–500 words with code.run-verified count in range", "passed": true, "evidence": [45, 51]}, {"criterion": "fees.md has all 5 rows, each marked mock, with dental/physiotherapy 'to be announced'", "passed": true, "evidence": [47]}, {"criterion": "Coverage paragraph reproduces MOCK 2 details exactly including exchange students not enrolled", "passed": true, "evidence": [45]}, {"criterion": "Explicit conflict paragraph on MOCK 3 vs MOCK 1 with no invented resolution", "passed": true, "evidence": [45]}, {"criterion": "Headed section listing undeterminable costs incl. part-time insurance status", "passed": true, "evidence": [45]}, {"criterion": "social.md published, 80–120 words, with mock caveat, code.run-verified count", "passed": true, "evidence": [49, 51]}]}
- Event 86: {"seq": 86, "time": "2026-12-18T17:25:04.503483+00:00", "kind": "review_result", "task": "t1", "reviewer": "fact_checker", "approved": true, "feedback": "Independently verified all three mock-only deliverables against the eight criteria. Imports a1/a2/a3 succeeded (seq 72/74/76); full reads confirm content (78/80/82); code.run recounts briefing 459 total / 406 no-head words, fees 195, social 111 total / 106 no-head (seq 84) — both briefings and social in range. Findings: (1) briefing uses only MOCK 1–4, no outside facts or invented quotes; (2) every deliverable carries explicit MOCK/illustrative labels and no figure is presented as a published fee; (3) fees.md has all five rows, each flagged MOCK with a Source column (MOCK 1 rows 1–4; MOCK 4 row 5, 'to be announced'); (4) coverage reproduces MOCK 2 exactly, incl. exchange students not enrolled; (5) the 2023 'free' FAQ vs 2026–27 fees conflict is flagged and deliberately left unresolved; (6) the headed 'What you still cannot tell' section covers at-cost prices, dental/physio, part-time insurance, and basic-vs-other; (7) social post is 111/106 words with a mock caveat. No defects. Only cosmetic note: dates written '2026-27' (hyphen) vs source en dash — immaterial. Recommend approval for delivery.", "checks": [{"criterion": "A briefing of 400–500 words (word count verified) explains what a visit to the on-campus health service costs for new students, using only MOCK 1–4 with no outside facts, invented quotes or interviews.", "passed": true, "evidence": [78, 84]}, {"criterion": "The briefing and every deliverable explicitly label all figures as mock/illustrative and do not present them as published fees.", "passed": true, "evidence": [78, 80, 82]}, {"criterion": "A fee table lists doctor consultation (full-time HKD 60 / part-time HKD 250), basic medicines up to three days included, other medicines at cost, laboratory tests from HKD 150 at cost, and dental/physiotherapy as 'to be announced' — each row marked as mock.", "passed": true, "evidence": [80]}, {"criterion": "Coverage is stated accurately from MOCK 2: full-time local and non-local students auto-enrolled, 80% reimbursement of other medicines and lab tests capped at HKD 2,000 per academic year, 90-day claim window; exchange students not enrolled and must hold own insurance.", "passed": true, "evidence": [78, 82]}, {"criterion": "The conflict between MOCK 3's 2023 'free for students' FAQ and MOCK 1's 2026–27 fees is flagged, not resolved by invention.", "passed": true, "evidence": [78]}, {"criterion": "A clearly headed section lists costs a new student still cannot determine (e.g. actual 'at cost' medicine/lab prices, dental and physiotherapy fees, part-time student insurance status, what counts as 'basic' vs 'other').", "passed": true, "evidence": [78]}, {"criterion": "A social media post of 80–120 words (word count verified) gives what to check before a visit and carries a mock-materials caveat.", "passed": true, "evidence": [82, 84]}, {"criterion": "Deliverables are published as .md artifacts and independently reviewed by a fact-checker against these criteria before delivery.", "passed": true, "evidence": [72, 74, 76, 84]}]}

## Memory evolution

Before/after SHA256 snapshots are recorded per run in metrics.json.
Lessons live in agents/<id>/memory.jsonl with outcome labels; peer approval is not objective truth.

## Limits

No inference about model quality is possible from offline harness tests.
The action budget is persisted per run; resuming cannot reset it.
Reported token totals cover only API usage fields returned by completed calls, not failed requests/retries.
Human wait is the union of pending-request intervals; it can overlap productive work by other agents.