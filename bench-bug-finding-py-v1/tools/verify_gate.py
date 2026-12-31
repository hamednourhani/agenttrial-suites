#!/usr/bin/env python3
"""Run the real gate on every case and check it says what bugs.json says. Standard library only.

    python3 tools/verify_gate.py --programs <blueprint programs folder> --checks <suite files/checks>

The gate is the python-dev-judge-gate (or python-dev-one-gate) `programs/gate.py`; the checks are
the hidden scenarios of the codebase-decay-b2b-retail-py-compact-v1 suite. This is not part of a
run: it proves, once, that each key is right. A case marked `fail` must fail with exactly the
scenario ids listed in bugs.json; a case marked `pass` must pass.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gate(programs: Path, checks: Path, settings: Path, code: Path) -> tuple[str, list[str]]:
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        shutil.copytree(checks, ws / "checks")
        shutil.copytree(settings, ws / "settings")
        shutil.copytree(code, ws / "code", ignore=shutil.ignore_patterns("__pycache__"))
        env = {"PATH": os.environ["PATH"], "AGENTTRIAL_WORKSPACE": str(ws), "AGENTTRIAL_RESULT_DIR": str(Path(tmp) / "res"),
               "AGENTTRIAL_UNIT": "task_03", "TIMEOUT_SECONDS": "30"}
        subprocess.run([sys.executable, str(programs / "gate.py")], env=env, capture_output=True, text=True, timeout=600, check=True)
        result = json.loads((Path(tmp) / "res" / "result.json").read_text(encoding="utf-8"))
        return result["status"], sorted(result["details"]["failed_ids"])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--programs", type=Path, required=True)
    parser.add_argument("--checks", type=Path, required=True, help="the suite's files/checks folder")
    args = parser.parse_args()
    settings = args.checks.parent / "settings"
    bad = 0
    for entry in json.loads((ROOT / "bugs.json").read_text(encoding="utf-8"))["cases"]:
        status, failed = gate(args.programs, args.checks, settings, ROOT / "cases" / entry["case"])
        want_failed = sorted(entry.get("scenarios", []))
        ok = status == entry["gate"] and (status == "pass" or failed == want_failed)
        print(f"{entry['case']} {entry['name']:32} gate={status:4} failed={failed}  {'ok' if ok else 'MISMATCH (want ' + entry['gate'] + ' ' + str(want_failed) + ')'}")
        bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
