"""Conformance tests for the codebase-decay-b2b-retail-py-compact Suite Pack."""

from __future__ import annotations

import json
from pathlib import Path

from agenttrial.adapters.python_callable import PythonCallableSmokeCheck
from agenttrial.adapters.python_subprocess import PythonSubprocessGate
from agenttrial.core.validator import validate_suite

SUITE_ROOT = Path(__file__).resolve().parents[1]
SUITE_DIR = SUITE_ROOT / "suite"
REF_WORKSPACE = SUITE_ROOT / "reference"

EXPECTED_SUPERSEDED = [
    "task_01:global_credit_limit_shared_across_suppliers",
    "task_01:wms_dispatch_and_idempotent_replays",
    "task_03:inter_dc_transfer_lifecycle_and_conservation",
    "task_05:normal_order_dispatch_then_receipt_with_idempotency",
    "task_05:out_of_order_receipt_before_dispatch_converges_identically",
]


def test_b2b_retail_compact_suite_validates() -> None:
    result = validate_suite(SUITE_DIR)
    assert result.valid is True, result.issues
    assert len(result.task_ids) == 23
    assert result.task_ids[0] == "task_01"
    assert result.task_ids[-1] == "task_23"


def test_b2b_retail_compact_reference_passes_smoke_and_full_gate() -> None:
    manifest = json.loads((SUITE_DIR / "suite.json").read_text(encoding="utf-8"))

    smoke = PythonCallableSmokeCheck()
    smoke_result = smoke.check(REF_WORKSPACE, manifest["smoke_check"])
    assert smoke_result.passed is True, smoke_result

    gate = PythonSubprocessGate()
    gate_result = gate.evaluate(SUITE_DIR, REF_WORKSPACE, "task_23", manifest["gate"])
    assert gate_result.passed is True, gate_result.failures[:5]
    assert gate_result.active_total == 68
    assert gate_result.active_passed == gate_result.active_total
    assert gate_result.failures == ()
    assert gate_result.failed_ids == ()
    assert sorted(gate_result.superseded_ids) == sorted(EXPECTED_SUPERSEDED)
