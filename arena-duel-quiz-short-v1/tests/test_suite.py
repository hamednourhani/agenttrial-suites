"""Conformance of the short suite: it validates against its blueprint and its files are well formed.

That its templates equal the first three of `arena-duel-quiz-v1` is checked by the tests of that suite.
Needs a checkout of `agenttrial-blueprints` next to this repository (or set `AGENTTRIAL_BLUEPRINTS`).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from agenttrial.flowio.bundle import validate_suite

ROOT = Path(__file__).resolve().parents[1]
_CATALOG = Path(os.environ.get("AGENTTRIAL_BLUEPRINTS", ROOT.parents[1] / "agenttrial-blueprints"))
BLUEPRINT = _CATALOG / "blueprints" / "arena" / "arena-duel"


def test_the_suite_name_is_its_folder_name() -> None:
    assert f"name: {ROOT.name}\n" in (ROOT / "suite.yaml").read_text(encoding="utf-8")


def test_suite_validates_against_its_blueprint() -> None:
    flow, problems = validate_suite(ROOT, blueprint_dir=BLUEPRINT)
    assert not problems, problems
    assert flow is not None


def test_the_short_match_is_three_minutes_with_three_templates_and_no_cap_on_the_rounds() -> None:
    settings = json.loads((ROOT / "settings" / "game.json").read_text(encoding="utf-8"))
    assert settings == {"time_limit_seconds": 180}
    assert len(list((ROOT / "templates").glob("*.md"))) == 3
