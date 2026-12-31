"""Conformance of the sets suite: it validates against its blueprint, its templates and its guidance
are those of `arena-duel-quiz-v1` (the guidance with the paragraph about sets added), and the settings ask
for sets of two to four right options out of five, shown to the answerer in a shuffled order.

Needs a checkout of `agenttrial-blueprints` next to this repository (or set `AGENTTRIAL_BLUEPRINTS`
to its folder) and the agenttrial environment.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import yaml
from agenttrial.flowio.bundle import validate_suite

ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT.parent / "arena-duel-quiz-v1"
_CATALOG = Path(os.environ.get("AGENTTRIAL_BLUEPRINTS", ROOT.parents[1] / "agenttrial-blueprints"))
BLUEPRINT = _CATALOG / "blueprints" / "arena" / "arena-duel"


def test_the_suite_name_is_its_folder_name() -> None:
    assert f"name: {ROOT.name}\n" in (ROOT / "suite.yaml").read_text(encoding="utf-8")


def test_suite_validates_against_its_blueprint() -> None:
    flow, problems = validate_suite(ROOT, blueprint_dir=BLUEPRINT)
    assert not problems, problems
    assert flow is not None


def test_the_templates_are_the_fifteen_of_the_full_suite() -> None:
    names = sorted(p.name for p in (ROOT / "templates").glob("*.md"))
    assert names == [f"t{i:02d}.md" for i in range(1, 16)]
    for name in names:
        assert (ROOT / "templates" / name).read_text(encoding="utf-8") == (FULL / "templates" / name).read_text(encoding="utf-8")


def test_the_guidance_is_the_one_of_the_full_suite_plus_the_paragraph_about_sets() -> None:
    full = (FULL / "prompts" / "guidance.md").read_text(encoding="utf-8").rstrip("\n")
    sets = (ROOT / "prompts" / "guidance.md").read_text(encoding="utf-8")
    assert sets.startswith(full + "\n\n") and "THIS MATCH USES SETS OF RIGHT OPTIONS" in sets
    assert "between two and four of them are correct" in sets


def test_the_settings_ask_for_sets_of_two_to_four_right_options_and_a_time_limit_only() -> None:
    settings = json.loads((ROOT / "settings" / "game.json").read_text(encoding="utf-8"))
    assert settings == {"time_limit_seconds": 300, "answer_mode": "many", "correct": {"min": 2, "max": 4}, "shuffle_options": True}


def test_ascii_only() -> None:
    for path in ROOT.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            path.read_text(encoding="utf-8").encode("ascii")


def test_the_suite_files_name_only_the_folders_the_blueprint_expects() -> None:
    doc = yaml.safe_load((ROOT / "suite.yaml").read_text(encoding="utf-8"))["spec"]
    assert doc["blueprint"] == "arena-duel"
    assert {f["to"] for f in doc["files"]} == {"prompts", "templates", "settings"}
