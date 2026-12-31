"""Checks on the trap-question suite: files agree, keys are readable, the key scores its own answers."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("trap_build", ROOT / "tools" / "build.py")
assert _spec and _spec.loader
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)  # the question list lives in the build tool


def _keys() -> dict[str, dict]:
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "key").glob("*.json"))}


def test_every_task_has_a_question_and_a_key() -> None:
    keys = _keys()
    assert len(keys) == len(build.QUESTIONS) == 27
    for cid in keys:
        assert (ROOT / "tasks" / f"{cid}.md").is_file()
        assert (ROOT / "cases" / cid / "question.txt").is_file()


def test_the_files_match_the_build_tool() -> None:
    """The committed files are what the tool writes: nobody edited a key by hand."""
    for n, (_, _, text, answer, accept, _) in enumerate(build.QUESTIONS, 1):
        cid = build.case_id(n)
        assert (ROOT / "cases" / cid / "question.txt").read_text(encoding="utf-8") == text + "\n"
        key = _keys()[cid]
        assert key["answer"] == answer and key["accept"] == accept


def test_levels_and_controls() -> None:
    tags = [k["tags"][0] for k in _keys().values()]
    assert tags.count("control") == 3
    assert {t for t in tags if t != "control"} == {"level_1", "level_2", "level_3", "level_4"}
    assert tags == sorted(tags, key=lambda t: (t == "control", t))  # simple to hard, controls last


def test_a_trap_is_never_the_right_answer() -> None:
    for cid, key in _keys().items():
        if "control" in key["tags"]:
            assert "trap" not in key
        else:
            assert key["trap"] and key["trap"] != key["answer"], cid


def test_ascii_only() -> None:
    for path in ROOT.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            path.read_text(encoding="utf-8").encode("ascii")
