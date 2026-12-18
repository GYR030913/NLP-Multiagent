import json
import tempfile
import unittest
from pathlib import Path

from collab.config import Config
from collab.engine import Engine
from collab.prompts import system_prompt
from collab.scenarios import discover, load_scenario
from collab.store import Store
from collab.tools import Tools
from scripts.evaluate_final_exam import (
    evaluate_final_exam,
    export_final_exam,
)
from scripts.prepare_final_round import prepare


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "NLP_Final_Test"
PACKAGE = DATA / "10_clinic_cost_briefing"


class FinalPackageTests(unittest.TestCase):
    def test_system_prompt_forbids_null_reviewer_on_finish(self):
        scenario = load_scenario(PACKAGE)
        prompt = system_prompt(scenario["roles"]["chief_editor"])
        self.assertIn("Never omit reviewer", prompt)
        self.assertIn("null, None", prompt)
        self.assertIn("actual role ID", prompt)
        self.assertIn("one implementer, one independent QA review", prompt)
        self.assertIn("Do not add a separate release review", prompt)

    def test_instructor_package_format_is_loaded_without_changing_prompts(self):
        packages = discover(DATA)
        self.assertEqual(
            [path.name for path in packages],
            [
                "08_lost_and_found",
                "09_reusable_cups_fact_check",
                "10_clinic_cost_briefing",
            ],
        )
        scenario = load_scenario(PACKAGE)
        self.assertEqual(
            set(scenario["roles"]),
            {"chief_editor", "reporter", "fact_checker", "editor"},
        )
        self.assertEqual(len(scenario["tasks"]), 1)
        self.assertEqual(scenario["tasks"][0]["file"], "02_task.md")
        self.assertIn("Use only the mock materials", scenario["tasks"][0]["text"])
        self.assertEqual(scenario["metadata"]["package_id"], "10")

    def test_task_policy_disables_web_tools_and_is_enforced(self):
        scenario = load_scenario(PACKAGE)
        role = scenario["roles"]["reporter"]
        self.assertIn(
            "web.search, web.fetch, git.push",
            system_prompt(role, scenario["metadata"]["policy"]),
        )
        with tempfile.TemporaryDirectory() as temp:
            store = Store(Path(temp), "final_10_test")
            Engine.create(store, scenario)
            config = Config("newapi", "https://example.test/v1", "model", "key")
            engine = Engine(store, config, None, Tools(store, config))
            task_id = engine.submit(scenario["tasks"][0]["text"])
            task = engine.state["tasks"][task_id]
            before = len(engine.state["events"])
            with self.assertRaisesRegex(ValueError, "disabled by this task policy"):
                engine.execute_tool(task, {"name": "web.fetch", "args": {}})
            self.assertEqual(len(engine.state["events"]), before)
            self.assertEqual(engine.state["sources"], {})
            self.assertEqual(engine.state["policy"]["disabled_tools"],
                             ["web.search", "web.fetch", "git.push"])


class FinalEvaluationTests(unittest.TestCase):
    def test_prepare_and_evaluate_one_available_package_out_of_ten(self):
        with tempfile.TemporaryDirectory() as temp:
            runtime = Path(temp) / "final_001"
            empty = evaluate_final_exam(runtime, DATA)
            self.assertEqual(empty["expected_tasks"], 10)
            self.assertEqual(empty["available_packages"], 3)
            self.assertEqual(empty["started_tasks"], 0)
            self.assertEqual(empty["completion_rate"], 0)
            self.assertEqual(empty["tasks"][0]["status"], "package_unavailable")
            self.assertEqual(empty["tasks"][9]["status"], "not_started")

            first = prepare(runtime, DATA, ["10"])
            self.assertEqual(len(first), 1)
            self.assertEqual(first[0]["action"], "created")
            second = prepare(runtime, DATA, ["10"])
            self.assertEqual(second[0]["action"], "preserved")

            store = Store(runtime, first[0]["group"])
            state = store.load()
            self.assertEqual(state["policy"]["disabled_tools"][:2],
                             ["web.search", "web.fetch"])
            state["runs"]["r1"] = {
                "id": "r1",
                "root": "t1",
                "status": "completed",
                "private": False,
                "started_at": "2026-12-19T00:00:00+00:00",
                "finished_at": "2026-12-19T00:01:00+00:00",
                "fatal_error": False,
                "model_calls": 3,
                "actions_used": 3,
                "max_actions": 360,
                "budget_exhausted": False,
                "tokens": 120,
                "provider": "newapi",
                "model": "test-model",
                "memory_before": {},
                "memory_after": {},
            }
            state["tasks"]["t1"] = {
                "id": "t1",
                "run": "r1",
                "kind": "work",
                "parent": None,
                "description": state["scenario"]["tasks"][0]["text"],
                "status": "completed",
            }
            store.save(state)

            result = evaluate_final_exam(runtime, DATA)
            self.assertEqual(result["prepared_groups"], 1)
            self.assertEqual(result["started_tasks"], 1)
            self.assertEqual(result["completed_tasks"], 1)
            self.assertAlmostEqual(result["completion_rate"], 0.1)
            self.assertEqual(result["total_model_calls"], 3)
            self.assertEqual(result["total_reported_tokens"], 120)
            self.assertEqual(result["tasks"][9]["run_id"], "r1")

            output = export_final_exam(runtime, DATA)
            saved = json.loads(
                (output / "final_exam_metrics.json").read_text(encoding="utf-8")
            )
            self.assertEqual(saved["expected_tasks"], 10)
            self.assertIn(
                "Campus Clinic Cost Briefing",
                (output / "final_exam_report.md").read_text(encoding="utf-8"),
            )


if __name__ == "__main__":
    unittest.main()
