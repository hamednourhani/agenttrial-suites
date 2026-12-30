#!/usr/bin/env python3
"""Build the cases, the task texts and the keys from base/ and bugs.json. Standard library only.

    python3 tools/build.py

It rewrites cases/, tasks/, key/ and suite.yaml, so those folders are never edited by hand. A case
is base/ with the edits of its entry in bugs.json. The key's line number is where the entry's
`anchor` text sits in the changed file.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WITHIN = 3  # lines around the planted line that still count as "the right place"


def apply(source: str, edits: list[dict]) -> str:
    for edit in edits:
        count = source.count(edit["old"])
        assert count == edit.get("count", 1), f"{edit['old'][:40]!r} occurs {count} times"
        source = source.replace(edit["old"], edit["new"])
    return source


def task_text() -> str:
    spec = "\n\n".join((ROOT / "spec" / f"task_{n}.md").read_text(encoding="utf-8").strip() for n in ("01", "02", "03"))
    scenarios = (ROOT / "spec" / "scenarios_task_03.md").read_text(encoding="utf-8").strip()
    return (
        "Review the package in this case against the spec below. The package is meant to do everything "
        "in the three tasks.\n\n## The spec\n\n" + spec + "\n\n" + scenarios.replace("# ", "## ", 1) + "\n"
    )


def main() -> None:
    doc = json.loads((ROOT / "bugs.json").read_text(encoding="utf-8"))
    for folder in ("cases", "tasks", "key"):
        shutil.rmtree(ROOT / folder, ignore_errors=True)
        (ROOT / folder).mkdir()
    base = ROOT / "base" / "b2b_retail"
    text = task_text()
    for entry in doc["cases"]:
        case = entry["case"]
        target = ROOT / "cases" / case / "b2b_retail"
        shutil.copytree(base, target)
        system = target / "system.py"
        changed = apply(system.read_text(encoding="utf-8"), entry["edits"])
        system.write_text(changed, encoding="utf-8")
        (ROOT / "tasks" / f"{case}.md").write_text(text, encoding="utf-8")
        targets = []
        if "anchor" in entry:
            assert changed.count(entry["anchor"]) == 1, f"{case}: the anchor must occur once"
            line = next(i for i, t in enumerate(changed.splitlines(), 1) if entry["anchor"] in t)
            item = {"id": entry["name"], "file": "b2b_retail/system.py", "line": line, "within": WITHIN}
            if entry["scenarios"]:
                item["scenario"] = entry["scenarios"]
            targets = [item]
        key = {"rule": "location", "tags": entry["tags"], "targets": targets}
        (ROOT / "key" / f"{case}.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    ids = [e["case"] for e in doc["cases"]]
    head = (
        "kind: Suite\nversion: v2\nname: bench-bug-finding-py-v1\nspec:\n"
        "  blueprint: bench-answer-score\n"
        "  description: Find planted bugs in a finished Python package (B2B retail, tasks 1 to 3); six cases with one planted bug and two clean\n"
        "  tasks:\n"
    )
    body = "".join(f"  - id: {c}\n    file: tasks/{c}.md\n" for c in ids)
    tail = "  files:\n  - from: prompts\n    to: prompts\n  - from: cases\n    to: cases\n  - from: key\n    to: key\n"
    (ROOT / "suite.yaml").write_text(head + body + tail, encoding="utf-8")
    print(f"built {len(ids)} cases")


if __name__ == "__main__":
    main()
