"""Conformance tests for the b2b-retail-py Suite Pack against real agenttrial adapters."""

from __future__ import annotations

import json
from pathlib import Path

from agenttrial.adapters.python_callable import PythonCallableSmokeCheck
from agenttrial.adapters.python_subprocess import PythonSubprocessGate
from agenttrial.core.validator import validate_suite

REPO_ROOT = Path(__file__).resolve().parents[1]
SUITE_DIR = REPO_ROOT / "suites" / "b2b-retail-py"
REF_WORKSPACE = REPO_ROOT / "reference" / "b2b-retail-py"

EXPECTED_SUPERSEDED = [
    "task_03:global_credit_limit_shared_across_suppliers",
    "task_05:wms_dispatch_and_idempotent_replays",
    "task_09:inter_dc_transfer_lifecycle_and_conservation",
    "task_13:normal_order_dispatch_then_receipt_with_idempotency",
    "task_13:out_of_order_receipt_before_dispatch_converges_identically",
]


def test_b2b_retail_suite_validates() -> None:
    result = validate_suite(SUITE_DIR)
    assert result.valid is True, result.issues
    assert len(result.task_ids) == 37
    assert result.task_ids[0] == "task_01"
    assert result.task_ids[-1] == "task_37"


def test_b2b_retail_reference_passes_smoke_and_full_gate() -> None:
    manifest = json.loads((SUITE_DIR / "suite.json").read_text(encoding="utf-8"))

    smoke = PythonCallableSmokeCheck()
    smoke_result = smoke.check(REF_WORKSPACE, manifest["smoke_check"])
    assert smoke_result.passed is True, smoke_result

    gate = PythonSubprocessGate()
    gate_result = gate.evaluate(SUITE_DIR, REF_WORKSPACE, "task_37", manifest["gate"])
    assert gate_result.passed is True, gate_result.failures[:5]
    assert gate_result.active_total > 0
    assert gate_result.active_passed == gate_result.active_total
    assert gate_result.failures == ()
    assert gate_result.failed_ids == ()
    assert sorted(gate_result.superseded_ids) == sorted(EXPECTED_SUPERSEDED)
