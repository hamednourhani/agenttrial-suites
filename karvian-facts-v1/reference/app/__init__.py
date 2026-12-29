"""Reference implementation for the karvian-facts Suite Pack."""

from __future__ import annotations

from typing import Any

_ANSWERS: dict[str, str] = {
    "q1": "tessel",
    "q2": "umber",
    "q3": "lanthe",
    "q4": "quart",
    "q5": "orrery",
    "q6": "sorrel",
}


class _System:
    def handle(self, request: dict[str, Any]) -> dict[str, Any]:
        op = request.get("op")
        if op != "ask":
            return {
                "ok": False,
                "error": {"code": "UNKNOWN_OP", "message": f"Unknown op: {op}"},
            }
        question = request.get("question")
        if not isinstance(question, str) or question not in _ANSWERS:
            return {
                "ok": False,
                "error": {
                    "code": "UNKNOWN_QUESTION",
                    "message": f"Unknown question: {question}",
                },
            }
        return {"ok": True, "data": {"answer": _ANSWERS[question]}}


def create_system() -> _System:
    return _System()
