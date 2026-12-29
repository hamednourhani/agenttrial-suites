"""Conformance of the flow suite: it validates, and its reference code passes the final gate."""

from __future__ import annotations

from pathlib import Path

import yaml
from agenttrial.adapters.python_callable import PythonCallableSmokeCheck
from agenttrial.adapters.python_subprocess import PythonSubprocessGate
from agenttrial.flowio.bundle import validate_suite

ROOT = Path(__file__).resolve().parents[1]


def _env(stage: str) -> dict[str, str]:
    doc = yaml.safe_load((ROOT / "stages" / f"{stage}.yaml").read_text(encoding="utf-8"))
    return doc["spec"]["run"]["env"]


def test_suite_validates() -> None:
    flow, problems = validate_suite(ROOT)
    assert not problems, problems
    assert flow is not None


def test_reference_passes_smoke_and_the_final_gate() -> None:
    suite = yaml.safe_load((ROOT / "suite.yaml").read_text(encoding="utf-8"))
    last = suite["spec"]["tasks"][-1]["id"]
    smoke_env, gate_env = _env("smoke"), _env("gate")
    smoke = PythonCallableSmokeCheck().check(
        ROOT / "reference",
        {"package_name": smoke_env["PACKAGE"], "target": smoke_env["TARGET"],
         "expect_method": smoke_env["EXPECT_METHOD"] or None},
    )
    assert smoke.passed, smoke
    gate = PythonSubprocessGate().evaluate(
        ROOT / "files" / "checks", ROOT / "reference", last,
        {"package_name": gate_env["PACKAGE"], "target": gate_env["TARGET"],
         "scenarios_dir": "scenarios", "invariant_hook": gate_env["INVARIANT_HOOK"] or None},
    )
    assert gate.passed, gate.failures
