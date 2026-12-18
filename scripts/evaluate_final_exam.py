"""Evaluate the instructor's ten standalone final-exam packages."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from collab.report import metrics
from scripts.prepare_final_round import available_packages, load_catalog


def final_states(runtime):
    """Map package ID to group/state, ignoring mid-test runtime groups."""
    runtime = Path(runtime)
    states = {}
    if not runtime.exists():
        return states
    for state_path in sorted(runtime.glob("*/state.json")):
        state = json.loads(state_path.read_text(encoding="utf-8"))
        metadata = state.get("scenario", {}).get("metadata", {})
        if metadata.get("suite") != "final_exam":
            continue
        package_id = metadata.get("package_id")
        if package_id in states:
            raise ValueError(f"Multiple final-exam groups for package {package_id}")
        states[package_id] = {
            "group": state_path.parent.name,
            "state": state,
        }
    return states


def evaluate_final_exam(runtime, data_root="NLP_Final_Test"):
    catalog = load_catalog(data_root)
    packages = available_packages(data_root)
    states = final_states(runtime)
    results = []
    selected_rows = []

    for catalog_task in catalog["tasks"]:
        package_id = catalog_task["package_id"]
        result = {
            "package_id": package_id,
            "title": catalog_task["title"],
            "team": catalog_task["team"],
            "package_available": package_id in packages,
            "group": None,
            "status": (
                "package_unavailable"
                if package_id not in packages
                else "not_started"
            ),
            "run_id": None,
            "success": False,
            "metrics": None,
            "duplicate_runs": [],
            "excluded_runs": [],
        }
        results.append(result)

        if package_id not in states:
            continue

        item = states[package_id]
        state = item["state"]
        result["group"] = item["group"]
        scenario = state["scenario"]
        if len(scenario["tasks"]) != 1:
            raise ValueError(
                f"Final-exam package {package_id} must contain exactly one task"
            )
        expected_text = scenario["tasks"][0]["text"]
        rows_by_id = {row["run_id"]: row for row in metrics(state)["runs"]}
        ordered_runs = sorted(
            state["runs"].items(), key=lambda pair: pair[1]["started_at"]
        )

        for run_id, run in ordered_runs:
            if run.get("private"):
                result["excluded_runs"].append(
                    {"run_id": run_id, "reason": "private"}
                )
                continue
            root = state["tasks"][run["root"]]
            if root["description"] != expected_text:
                result["excluded_runs"].append(
                    {"run_id": run_id, "reason": "not_package_task"}
                )
                continue
            row = rows_by_id[run_id]
            if result["run_id"] is not None:
                result["duplicate_runs"].append(
                    {
                        "run_id": run_id,
                        "selected_run_id": result["run_id"],
                        "metrics": row,
                    }
                )
                continue
            result.update(
                {
                    "run_id": run_id,
                    "status": row["status"],
                    "success": row["success"],
                    "metrics": row,
                }
            )
            selected_rows.append(row)

    expected = catalog["expected_tasks"]
    started = len(selected_rows)
    completed = sum(row["success"] for row in selected_rows)
    total_subtasks = sum(row["subtasks_total"] for row in selected_rows)
    completed_subtasks = sum(
        row["subtasks_completed"] for row in selected_rows
    )
    return {
        "suite": "final_exam",
        "expected_tasks": expected,
        "available_packages": len(packages),
        "prepared_groups": len(states),
        "started_tasks": started,
        "completed_tasks": completed,
        "not_started_tasks": expected - started,
        "completion_rate": completed / expected,
        "attempted_task_success_rate": (
            completed / started if started else None
        ),
        "total_subtasks": total_subtasks,
        "completed_subtasks": completed_subtasks,
        "subtask_completion_rate": (
            completed_subtasks / total_subtasks if total_subtasks else None
        ),
        "total_duration_seconds": round(
            sum(row["duration_seconds"] for row in selected_rows), 3
        ),
        "total_human_wait_seconds": round(
            sum(row["human_wait_seconds"] for row in selected_rows), 3
        ),
        "total_model_calls": sum(
            row["model_calls"] for row in selected_rows
        ),
        "total_reported_tokens": sum(
            row["reported_tokens"] for row in selected_rows
        ),
        "tasks": results,
        "measurement": (
            "Ten standalone instructor packages are expected. Each package "
            "must use a fresh group. Only the first matching public attempt "
            "is counted; unfinished or missing tasks are not successful. "
            "This is a harness acceptance metric, not an instructor quality score."
        ),
    }


def format_percentage(value):
    return f"{value:.2%}" if value is not None else "N/A"


def render_final_report(result):
    lines = [
        "# Final Examination Evaluation Report",
        "",
        "Success requires independent review and human acceptance.",
        "This harness metric is not an official instructor score.",
        "",
        "## Overall",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Expected instructor packages | {result['expected_tasks']} |",
        f"| Instructor packages available locally | {result['available_packages']} |",
        f"| Isolated groups prepared | {result['prepared_groups']} |",
        f"| Started tasks | {result['started_tasks']} |",
        f"| Accepted tasks | {result['completed_tasks']} |",
        f"| Completion rate over all expected tasks | {format_percentage(result['completion_rate'])} |",
        f"| Attempted-task success rate | {format_percentage(result['attempted_task_success_rate'])} |",
        f"| Completed work subtasks | {result['completed_subtasks']}/{result['total_subtasks']} |",
        f"| Sum of run durations (seconds) | {result['total_duration_seconds']} |",
        f"| Human wait (seconds) | {result['total_human_wait_seconds']} |",
        f"| Model calls | {result['total_model_calls']} |",
        f"| Reported tokens | {result['total_reported_tokens']} |",
        "",
        "## Per-package results",
        "",
        "| ID | Team | Title | Package | Status | Run | Success | Subtasks |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for task in result["tasks"]:
        row = task["metrics"]
        subtasks = (
            f"{row['subtasks_completed']}/{row['subtasks_total']}"
            if row
            else "N/A"
        )
        lines.append(
            f"| {task['package_id']} | {task['team']} | {task['title']} | "
            f"{'available' if task['package_available'] else 'not supplied'} | "
            f"{task['status']} | {task['run_id'] or 'N/A'} | "
            f"{task['success']} | {subtasks} |"
        )
    lines += [
        "",
        "## Measurement",
        "",
        result["measurement"],
        "",
        "Mid-test results use a separate evaluator and denominator. "
        "Private and unrelated custom runs are excluded. Duplicate attempts "
        "and failed attempts remain available in the JSON report.",
        "",
    ]
    return "\n".join(lines)


def export_final_exam(runtime, data_root="NLP_Final_Test", output=None):
    runtime = Path(runtime)
    output = Path(output) if output else runtime / "final_exam"
    result = evaluate_final_exam(runtime, data_root)
    output.mkdir(parents=True, exist_ok=True)
    (output / "final_exam_metrics.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (output / "final_exam_report.md").write_text(
        render_final_report(result), encoding="utf-8"
    )
    return output


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate all ten instructor final-exam packages."
    )
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--data", default="NLP_Final_Test")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    output = export_final_exam(args.runtime, args.data, args.output)
    print(f"Final-exam evaluation saved to: {output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
