# Instructor final-exam benchmark runbook

This runbook covers the ten standalone English task packages in the
instructor's final-exam README. It does not change or replace the earlier
`NLP_Mid_Test` six-task benchmark.

## Current inputs

The instructor's attachment consists of:

- `README.md`, which lists all ten expected packages and their administration
  rules;
- `10_clinic_cost_briefing/`, the only package supplied so far, containing four
  role prompts and one task prompt.

The attachment's `DS_Store` is macOS metadata and was not imported. The three
task-package files under `NLP_Final_Test/10_clinic_cost_briefing/` are byte-for-byte
copies of the supplied files. `NLP_Final_Test/catalog.json` records the ten
titles from the instructor README. `scenario.json` records our non-content run
metadata and is not part of the instructor's task text.

The final package is a single task assigned to a fresh, isolated four-agent
group. Do not submit it to a mid-test group and do not reuse mid-test memory.
Each later final package must likewise get its own fresh group.

The supplied task says to use only its mock materials and not browse. The
package policy therefore rejects `web.search`, `web.fetch`, and `git.push`
at tool execution time as well as telling every agent that they are disabled.
No Tavily key is needed.

## Local configuration

The ignored local file `.env` already contains the endpoint, model and
non-secret limits. Put the instructor-issued key only in its empty
`LLM_API_KEY=` field. Never commit this file or paste the key into chat or a
run log.

```text
LLM_BASE_URL=https://test-new-api.hkchat.app/v1
LLM_MODEL=t2_deepseek-v4-1-flash-1017_fp8_1m
```

The prepared `.venv` uses Python 3.11.15. Check configuration, Docker, the
sandbox image, and the real model call before starting a recorded run:

```powershell
.\.venv\Scripts\python.exe scripts\probe_api.py
.\.venv\Scripts\python.exe -m collab doctor
```

The probe must report `key_configured: true` and `connection_ok: true`.
Provider error details should be recorded without exposing credentials.

## Isolated run

`runtime/final_001/final_10_clinic_cost_briefing/` has already been prepared
without an API call. To prepare missing groups for other supplied packages,
use the same command with another fresh runtime only when necessary:

```powershell
.\.venv\Scripts\python.exe scripts\prepare_final_round.py --runtime runtime\final_001
```

The command preserves an existing group and creates only missing groups. It
refuses to put a final-exam group into a runtime containing a mid-test group.

After the key and probe succeed, start the task:

```powershell
.\.venv\Scripts\python.exe -m collab --runtime runtime\final_001 post final_10_clinic_cost_briefing --task 1 --steps 30
```

The model may pause with a numbered human request. The instructor is the human
requester. Do not answer for the instructor or invent a plausible answer.
Relay the instructor's actual answer and continue:

```powershell
.\.venv\Scripts\python.exe -m collab --runtime runtime\final_001 status final_10_clinic_cost_briefing
.\.venv\Scripts\python.exe -m collab --runtime runtime\final_001 answer final_10_clinic_cost_briefing q1 "instructor's actual answer"
.\.venv\Scripts\python.exe -m collab --runtime runtime\final_001 resume final_10_clinic_cost_briefing --steps 30
```

Use the request ID and wording actually shown by the platform. The task is
intended to allow genuine clarification about the readers and unresolved
costs, so an answer may be needed before completion. Approval requests and
final acceptance are also human decisions; inspect the actual deliverables
first. If the instructor is present, the human can interact directly with the
same runtime using the CLI or UI.

If a model/network interruption occurs, resume the same run. Preserve failed
attempts and do not delete state to improve a result. After the human accepts
or rejects delivery, export the complete trace:

```powershell
.\.venv\Scripts\python.exe -m collab --runtime runtime\final_001 export final_10_clinic_cost_briefing
```

Outputs are under
`runtime/final_001/final_10_clinic_cost_briefing/export/`.

## Reporting without mixing cohorts

Generate the final-exam report:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_final_exam.py --runtime runtime\final_001
```

It always uses the instructor README's denominator of ten packages. It reports
missing instructor packages, unstarted prepared groups, the first public
attempt of each task, duplicates, failures, completion, subtasks, elapsed
time, human wait, calls, and reported tokens. The JSON is the reproducible
source for the final report and the Markdown is its human-readable rendering.

The earlier six-task mid-test evaluation remains:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_benchmark.py --runtime <mid-test-runtime>
```

The two evaluators deliberately have separate denominators. The instructor
README calls the ten final packages independent tasks and does not state that
they reuse the prior mid-test six tasks. Consequently the final write-up
should present the six-task mid-test results and ten-package final results in
separate tables, with a combined descriptive total only after the instructor
confirms the intended denominator. Do not average their percentages or count
the same run in both cohorts.

At preparation time, only package 10 is available and its group has no run
yet. The final report therefore correctly shows 1/10 packages available and
0/10 completed, not a result for the missing nine packages.
