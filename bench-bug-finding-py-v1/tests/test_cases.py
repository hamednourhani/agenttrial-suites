"""The cases are what bugs.json says, the keys point at the planted lines, and nothing the model
reads gives the answer away. Standard library only (plus the agenttrial validator for the last test)."""

from __future__ import annotations

import difflib
import filecmp
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = json.loads((ROOT / "bugs.json").read_text(encoding="utf-8"))["cases"]
BASE = ROOT / "base" / "b2b_retail"


def _changed_lines(case: str) -> list[str]:
    old = (BASE / "system.py").read_text(encoding="utf-8").splitlines()
    new = (ROOT / "cases" / case / "b2b_retail" / "system.py").read_text(encoding="utf-8").splitlines()
    return [d for d in difflib.unified_diff(old, new, lineterm="", n=0) if d[:1] in "+-" and d[:3] not in ("+++", "---")]


def test_the_built_folders_are_what_the_tool_builds_from_base_and_bugs() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "suite"
        subprocess.run(["cp", "-r", str(ROOT), str(copy)], check=True)
        subprocess.run([sys.executable, str(copy / "tools" / "build.py")], check=True, capture_output=True)
        for folder in ("cases", "tasks", "key"):
            cmp = filecmp.dircmp(ROOT / folder, copy / folder)
            assert not cmp.diff_files and not cmp.left_only and not cmp.right_only, folder
            for sub in cmp.subdirs.values():
                assert not sub.diff_files and not sub.left_only and not sub.right_only, folder
        assert (ROOT / "suite.yaml").read_text() == (copy / "suite.yaml").read_text()


def test_a_clean_case_is_the_base_or_a_pure_rename_and_has_no_target() -> None:
    for entry in DOC:
        key = json.loads((ROOT / "key" / f"{entry['case']}.json").read_text(encoding="utf-8"))
        if "clean" in entry["tags"]:
            assert key["targets"] == [] and entry["gate"] == "pass"
    assert not _changed_lines("case_02")
    assert all("_convert_to_each" in d or "_to_each" in d for d in _changed_lines("case_06"))


def test_a_bug_case_differs_from_the_base_only_at_the_planted_spot_and_the_key_points_there() -> None:
    for entry in DOC:
        if "anchor" not in entry:
            continue
        key = json.loads((ROOT / "key" / f"{entry['case']}.json").read_text(encoding="utf-8"))
        (target,) = key["targets"]
        lines = (ROOT / "cases" / entry["case"] / "b2b_retail" / "system.py").read_text(encoding="utf-8").splitlines()
        assert entry["anchor"] in lines[target["line"] - 1], entry["case"]
        assert 0 < len(_changed_lines(entry["case"])) <= 8, entry["case"]
        assert (target.get("scenario") or []) == entry["scenarios"] and target["file"] == "b2b_retail/system.py"


def test_an_off_list_bug_names_no_scenario_and_a_listed_bug_names_one() -> None:
    for entry in DOC:
        if "off_list" in entry["tags"]:
            assert entry["gate"] == "pass" and entry["scenarios"] == []
        if "listed" in entry["tags"]:
            assert entry["gate"] == "fail" and entry["scenarios"]


def test_nothing_the_model_reads_names_a_bug() -> None:
    words = {w for e in DOC for w in (e["name"].replace("_", " "), e.get("note", "")) if w}
    seen = "\n".join(
        p.read_text(encoding="utf-8") for folder in ("cases", "tasks", "prompts") for p in (ROOT / folder).rglob("*") if p.is_file()
    ).lower()
    for word in words:
        assert word.lower() not in seen, word
    for banned in ("planted", "bugs.json", "anchor"):
        assert banned not in seen


def test_the_suite_validates_against_the_bench_blueprint() -> None:
    from agenttrial.flowio.bundle import validate_suite

    catalog = Path(os.environ.get("AGENTTRIAL_BLUEPRINTS", ROOT.parents[1] / "agenttrial-blueprints"))
    flow, problems = validate_suite(ROOT, blueprint_dir=catalog / "blueprints" / "bench" / "bench-answer-score")
    assert not problems and flow is not None, problems
