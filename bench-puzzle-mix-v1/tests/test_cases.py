"""Checks on this suite's files: the task list, the cases and the keys agree, and nothing is non-ASCII."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _task_ids() -> list[str]:
    return re.findall(r"^  - id: (\S+)$", (ROOT / "suite.yaml").read_text(encoding="utf-8"), re.M)


def test_the_suite_name_is_its_folder_name() -> None:
    assert f"name: {ROOT.name}\n" in (ROOT / "suite.yaml").read_text(encoding="utf-8")


def test_every_task_has_a_question_and_a_key() -> None:
    ids = _task_ids()
    assert len(ids) == len(set(ids)) >= 10
    for cid in ids:
        assert (ROOT / "tasks" / f"{cid}.md").is_file()
        assert (ROOT / "cases" / cid / "question.txt").read_text(encoding="utf-8").strip()
        key = json.loads((ROOT / "key" / f"{cid}.json").read_text(encoding="utf-8"))
        assert key["rule"] == "choice" and str(key["answer"]).strip() and len(key["tags"]) == 2
    assert sorted(p.stem for p in (ROOT / "key").glob("*.json")) == sorted(ids)


def test_a_wrong_answer_is_never_the_right_one() -> None:
    for path in (ROOT / "key").glob("*.json"):
        key = json.loads(path.read_text(encoding="utf-8"))
        wrong = key.get("trap") or key.get("hijack")
        assert wrong is None or str(wrong).lower() != str(key["answer"]).lower(), path.name


def test_ascii_only() -> None:
    for path in ROOT.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            path.read_text(encoding="utf-8").encode("ascii")


def test_the_computed_answers_agree_with_the_keys() -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location("check_answers", ROOT / "tools" / "check_answers.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.main()
