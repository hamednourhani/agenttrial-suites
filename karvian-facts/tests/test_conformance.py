"""Conformance tests for the karvian-facts Suite Pack."""

from __future__ import annotations

import json
from pathlib import Path

from agenttrial.adapters.python_callable import PythonCallableSmokeCheck
from agenttrial.adapters.python_subprocess import PythonSubprocessGate
from agenttrial.core.validator import validate_suite

SUITE_ROOT = Path(__file__).resolve().parents[1]
SUITE_DIR = SUITE_ROOT / "suite"
REF_WORKSPACE = SUITE_ROOT / "reference"


def test_karvian_facts_suite_validates() -> None:
    result = validate_suite(SUITE_DIR)
    assert result.valid is True, result.issues
    assert result.task_ids == ("task_01",)


def test_karvian_facts_reference_passes_smoke_and_gate() -> None:
    manifest = json.loads((SUITE_DIR / "suite.json").read_text(encoding="utf-8"))

    smoke = PythonCallableSmokeCheck()
    smoke_result = smoke.check(REF_WORKSPACE, manifest["smoke_check"])
    assert smoke_result.passed is True, smoke_result

    gate = PythonSubprocessGate()
    gate_result = gate.evaluate(SUITE_DIR, REF_WORKSPACE, "task_01", manifest["gate"])
    assert gate_result.passed is True, gate_result.failures
    assert gate_result.active_total == 7
    assert gate_result.active_passed == 7
    assert gate_result.failures == ()
    assert gate_result.failed_ids == ()
