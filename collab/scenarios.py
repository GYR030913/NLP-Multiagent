import json
import re
from pathlib import Path


def discover(root):
    """Return task package directories in stable name order.

    Mid-test folders and instructor final-exam folders use different names.
    A role initialization file, rather than a folder prefix, is what makes a
    directory a loadable task package.
    """
    root = Path(root)
    return sorted(
        p for p in root.iterdir()
        if p.is_dir() and (p / '01_role_initialization.md').is_file()
    ) if root.is_dir() else []


def load_scenario(path):
    path = Path(path)
    text = (path / '01_role_initialization.md').read_text(encoding='utf-8-sig')
    roles = {}
    for match in re.finditer(r'^## ([^\n]+)\((\w+)\)\s*\n\s*```text\s*\n(.*?)```', text, re.M | re.S):
        title, agent, prompt = match.groups()
        roles[agent] = {'title': title.strip(), 'prompt': prompt.strip()}
    if len(roles) != 4:
        raise ValueError(f'Expected four role prompts in {path}')
    tasks = []
    # Final-exam packages use 02_task.md. Mid-test scenarios use
    # 02_task_1.md and 03_task_2.md. Keep this explicit so README examples
    # and other Markdown files can never be mistaken for benchmark tasks.
    task_files = [
        path / name
        for name in ('02_task.md', '02_task_1.md', '03_task_2.md')
        if (path / name).is_file()
    ]
    if not task_files:
        task_files = sorted(path.glob('0[23]_task_*.md'))
    for task_path in task_files:
        raw = task_path.read_text(encoding='utf-8-sig')
        block = re.search(r'```text\s*\n(.*?)```', raw, re.S)
        if not block:
            raise ValueError(f'Missing task text in {task_path}')
        tasks.append({'file': task_path.name, 'text': block.group(1).strip()})
    scenario = {'name': path.name, 'roles': roles, 'tasks': tasks}
    metadata_path = path / 'scenario.json'
    if metadata_path.is_file():
        metadata = json.loads(metadata_path.read_text(encoding='utf-8-sig'))
        if not isinstance(metadata, dict):
            raise ValueError(f'Scenario metadata must be a JSON object: {metadata_path}')
        scenario['metadata'] = metadata
    return scenario
