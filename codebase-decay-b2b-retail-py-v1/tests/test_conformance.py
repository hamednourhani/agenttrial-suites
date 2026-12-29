"""Conformance of the suite: it validates against its blueprint, and its reference code passes the final gate.

Needs a checkout of `agenttrial-blueprints` next to this repository (or set
`AGENTTRIAL_BLUEPRINTS` to its folder) and the agenttrial environment (PyYAML, httpx, radon).
The smoke and gate code is the blueprint's own library.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import yaml
from agenttrial.flowio.bundle import validate_suite

ROOT = Path(__file__).resolve().parents[1]
_CATALOG = Path(os.environ.get("AGENTTRIAL_BLUEPRINTS", ROOT.parents[1] / "agenttrial-blueprints"))
BLUEPRINT = _CATALOG / "blueprints" / "longitudinal" / "python-dev-one-gate"


def _env(stage: str) -> dict[str, str]:
    """The blueprint's settings for a stage, with this suite's own arm laid over them."""
    doc = yaml.safe_load((BLUEPRINT / "stages" / f"{stage}.yaml").read_text(encoding="utf-8"))
    env = dict(doc["spec"]["run"]["env"])
    arm = ROOT / "treatments" / "unguided" / "treatment.yaml"
    if arm.is_file():
        over = yaml.safe_load(arm.read_text(encoding="utf-8"))["spec"].get("stages", {})
        env.update(over.get(stage, {}).get("run", {}).get("env", {}))
    return env


def test_suite_validates_against_its_blueprint() -> None:
    flow, problems = validate_suite(ROOT, blueprint_dir=BLUEPRINT)
    assert not problems, problems
    assert flow is not None


def test_reference_passes_smoke_and_the_final_gate() -> None:
    sys.path.insert(0, str(BLUEPRINT / "programs"))
    from lpy.python_callable import PythonCallableSmokeCheck
    from lpy.python_subprocess import PythonSubprocessGate

    suite = yaml.safe_load((ROOT / "suite.yaml").read_text(encoding="utf-8"))
    last = suite["spec"]["tasks"][-1]["id"]
    smoke_env, gate_env = _env("smoke"), _env("gate")
    smoke = PythonCallableSmokeCheck().check(
        ROOT / "reference",
        {
            "package_name": smoke_env["PACKAGE"],
            "target": smoke_env["TARGET"],
            "expect_method": smoke_env["EXPECT_METHOD"] or None,
        },
    )
    assert smoke.passed, smoke
    gate = PythonSubprocessGate().evaluate(
        ROOT / "files" / "checks",
        ROOT / "reference",
        last,
        {
            "package_name": gate_env["PACKAGE"],
            "target": gate_env["TARGET"],
            "scenarios_dir": "scenarios",
            "invariant_hook": gate_env["INVARIANT_HOOK"] or None,
        },
    )
    assert gate.passed, gate.failures
