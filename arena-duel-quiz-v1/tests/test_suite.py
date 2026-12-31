"""Conformance of the suite: it validates against its blueprint, the templates are numbered and
readable, the settings only hold names the blueprint knows, and the short suite stays a copy of the
first three templates of this one.

Needs a checkout of `agenttrial-blueprints` next to this repository (or set `AGENTTRIAL_BLUEPRINTS`
to its folder) and the agenttrial environment.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import yaml
from agenttrial.flowio.bundle import validate_suite

ROOT = Path(__file__).resolve().parents[1]
SHORT = ROOT.parent / "arena-duel-quiz-short-v1"
_CATALOG = Path(os.environ.get("AGENTTRIAL_BLUEPRINTS", ROOT.parents[1] / "agenttrial-blueprints"))
BLUEPRINT = _CATALOG / "blueprints" / "arena" / "arena-duel"
SETTING_NAMES = {"points", "max_turns", "time_limit_seconds", "options", "max_question_chars", "max_option_chars",
                 "first_asker_swaps", "history_questions", "audit", "infra_error_counts_as_no_answer", "stop_after_dead_rounds"}


def test_the_suite_name_is_its_folder_name() -> None:
    assert f"name: {ROOT.name}\n" in (ROOT / "suite.yaml").read_text(encoding="utf-8")


def test_suite_validates_against_its_blueprint() -> None:
    flow, problems = validate_suite(ROOT, blueprint_dir=BLUEPRINT)
    assert not problems, problems
    assert flow is not None


def test_the_templates_are_numbered_without_gaps_and_each_has_a_title_and_a_fairness_line() -> None:
    names = sorted(p.name for p in (ROOT / "templates").glob("*.md"))
    assert names == [f"t{i:02d}.md" for i in range(1, len(names) + 1)] and len(names) == 12
    for number, name in enumerate(names, 1):
        text = (ROOT / "templates" / name).read_text(encoding="utf-8")
        assert text.startswith(f"# Template {number}: "), name
        assert "What makes it hard:" in text and "Keep it fair:" in text, name


def test_the_settings_only_hold_names_the_blueprint_knows_and_fit_the_loop() -> None:
    settings = json.loads((ROOT / "settings" / "game.json").read_text(encoding="utf-8"))
    assert set(settings) <= SETTING_NAMES
    assert "max_turns" not in settings  # the time ends the match, the rounds are not capped
    assert settings["time_limit_seconds"] == 1500


def test_the_short_suite_is_the_first_three_templates_and_the_same_guidance_and_task() -> None:
    for name in ("t01.md", "t02.md", "t03.md"):
        assert (SHORT / "templates" / name).read_text(encoding="utf-8") == (ROOT / "templates" / name).read_text(encoding="utf-8")
    assert sorted(p.name for p in (SHORT / "templates").glob("*.md")) == ["t01.md", "t02.md", "t03.md"]
    for path in ("prompts/guidance.md", "tasks/match_01.md"):
        assert (SHORT / path).read_text(encoding="utf-8") == (ROOT / path).read_text(encoding="utf-8")
    short = json.loads((SHORT / "settings" / "game.json").read_text(encoding="utf-8"))
    assert "max_turns" not in short and short["time_limit_seconds"] == 180 and set(short) <= SETTING_NAMES


def test_the_readme_lists_every_template() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert re.findall(r"^\| `t(\d\d)` \|", readme, re.M) == [f"{i:02d}" for i in range(1, 13)]


def test_ascii_only() -> None:
    for folder in (ROOT, SHORT):
        for path in folder.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                path.read_text(encoding="utf-8").encode("ascii")


def test_the_suite_files_name_only_the_folders_the_blueprint_expects() -> None:
    doc = yaml.safe_load((ROOT / "suite.yaml").read_text(encoding="utf-8"))["spec"]
    assert doc["blueprint"] == "arena-duel"
    assert {f["to"] for f in doc["files"]} == {"prompts", "templates", "settings"}
