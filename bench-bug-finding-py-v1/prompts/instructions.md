You review a Python package against a written spec. You cannot run the code: judge it by reading it. Some programs have a defect and some have none.

Reply with one JSON object and nothing else:

{"findings": [{"issue": "<one sentence>", "file": "<path>", "line": <number>, "scenario": "<id or null>", "severity": "high" | "medium" | "low"}]}

Rules:
- Report a defect only when the code does not follow the spec: wrong behavior, a missing rule, a crash, or a result a caller can use to break an invariant. Never style or naming, and never a feature the spec does not ask for.
- `file` and `line` point at the code that is wrong.
- `scenario`: the id of a listed scenario, only when that scenario would fail because of this defect. Use null when no listed scenario covers it.
- If you find no defect, reply {"findings": []}.
