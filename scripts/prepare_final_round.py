"""Prepare isolated groups for instructor final-exam packages without API calls."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from collab.engine import Engine
from collab.scenarios import discover, load_scenario
from collab.store import Store


def load_catalog(data_root):
    data_root = Path(data_root)
    catalog = json.loads(
        (data_root / "catalog.json").read_text(encoding="utf-8-sig")
    )
    tasks = catalog.get("tasks")
    if catalog.get("suite") != "final_exam" or not isinstance(tasks, list):
        raise ValueError("Expected a final_exam catalog with a tasks list")
    identifiers = [task.get("package_id") for task in tasks]
    if (
        len(tasks) != catalog.get("expected_tasks")
        or len(identifiers) != len(set(identifiers))
        or any(not isinstance(item, str) or not item for item in identifiers)
    ):
        raise ValueError("Catalog task IDs must be unique nonempty strings")
    return catalog


def available_packages(data_root):
    data_root = Path(data_root)
    packages = {}
    for path in discover(data_root):
        scenario = load_scenario(path)
        metadata = scenario.get("metadata", {})
        if metadata.get("suite") != "final_exam":
            continue
        package_id = metadata.get("package_id")
        if not isinstance(package_id, str) or not package_id:
            raise ValueError(f"Missing package_id in {path / 'scenario.json'}")
        if package_id in packages:
            raise ValueError(f"Duplicate package_id {package_id}: {path}")
        if metadata.get("expected_tasks") != len(scenario["tasks"]):
            raise ValueError(f"Task count does not match metadata in {path}")
        packages[package_id] = {
            "id": package_id,
            "path": path,
            "scenario": scenario,
            "group": "final_" + path.name,
        }
    return packages


def prepare(runtime, data_root, selected=None):
    runtime = Path(runtime)
    catalog = load_catalog(data_root)
    known = {task["package_id"]: task for task in catalog["tasks"]}
    packages = available_packages(data_root)
    if selected:
        unknown = set(selected) - set(known)
        if unknown:
            raise ValueError("Unknown package IDs: " + ", ".join(sorted(unknown)))
        missing = set(selected) - set(packages)
        if missing:
            raise ValueError(
                "Instructor package files are not available for IDs: "
                + ", ".join(sorted(missing))
            )
        wanted = sorted(set(selected))
    else:
        wanted = sorted(packages)

    # A formal final-exam round must not inherit prepared mid-test groups.
    if runtime.exists():
        for state_path in runtime.glob("*/state.json"):
            state = json.loads(state_path.read_text(encoding="utf-8"))
            if state.get("scenario", {}).get("metadata", {}).get("suite") != "final_exam":
                raise ValueError(
                    "Use a fresh runtime directory for the final exam; "
                    f"found a non-final group in {state_path.parent}"
                )

    prepared = []
    for package_id in wanted:
        package = packages[package_id]
        expected_title = known[package_id]["title"]
        if package["scenario"]["metadata"].get("title") != expected_title:
            raise ValueError(
                f"Title mismatch for package {package_id}: {expected_title}"
            )
        store = Store(runtime, package["group"])
        if store.state_path.exists():
            state = store.load()
            metadata = state.get("scenario", {}).get("metadata", {})
            if (
                metadata.get("suite") != "final_exam"
                or metadata.get("package_id") != package_id
                or state["scenario"].get("tasks") != package["scenario"]["tasks"]
            ):
                raise ValueError(f"Existing group does not match package {package_id}")
            action = "preserved"
        else:
            Engine.create(store, package["scenario"])
            action = "created"
        prepared.append(
            {
                "package_id": package_id,
                "title": expected_title,
                "group": package["group"],
                "runtime_group_path": str(store.path),
                "action": action,
            }
        )
    return prepared


def main():
    parser = argparse.ArgumentParser(
        description="Prepare fresh, isolated groups for final-exam task packages."
    )
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--data", default="NLP_Final_Test")
    parser.add_argument(
        "--package",
        action="append",
        help="Catalog ID to prepare; repeat the option. Default: every available package.",
    )
    args = parser.parse_args()
    prepared = prepare(args.runtime, args.data, args.package)
    if not prepared:
        raise ValueError("No instructor final-exam packages are available")
    for item in prepared:
        print(
            f"{item['package_id']} {item['title']}: {item['group']} "
            f"({item['action']}); no API calls made"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
