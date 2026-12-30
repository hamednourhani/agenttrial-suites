# karvian-facts

> [!NOTE]
> **Version.** This suite is in the agenttrial 0.x format, so it does not run with agenttrial 1.0.
> Run it, and read or resume its results, with agenttrial 0.7.0 (or a later 0.7.x patch): `pip install "agenttrial>=0.7,<1"`.
> For agenttrial 1.0 use the matching `-v1` folder: `karvian-facts-v1`.

A minimal 1-task example Suite Pack for quickly trying [`agenttrial`](https://github.com/hamednourhani/agenttrial) and verifying `--context` A/B comparisons.

It asks an agent to implement `ask` for six fictional questions about the "Karvian Postal Convention (2019)". Without the fact sheet (`control`), the model must guess; with the fact sheet passed via `--context` (`with-fact`), it has the authoritative answers. Running with `--max-iters 1` prevents gate feedback from revealing the expected words on retry.

> **Blind-delivery note:** `README.md`, `reference/`, `treatments/`, and `tests/` live outside `suite/`. When running `agenttrial run --suite karvian-facts/suite`, only `suite/` is snapshotted and delivered to the agent.

## Contract

- Package: `app` exposing `create_system()` returning a fresh instance with `handle(request: dict) -> dict`.
- Response envelope:
  - Success: `{"ok": True, "data": {"answer": "<one lowercase word>"}}`
  - Failure: `{"ok": False, "error": {"code": "<UPPER_SNAKE_CODE>", "message": "<text>"}}`
- Operations & errors:
  - `{"op": "ask", "question": "q1".."q6"}` -> exact one-word lowercase answer.
  - Unknown question ID -> `UNKNOWN_QUESTION`.
  - Unknown `op` -> `UNKNOWN_OP`.
- Scenarios: **7** active scenarios (`answer_q1`..`answer_q6` + `unknown_question_rejected`), `0` superseded.

## Layout

- `suite/` - pure runtime Suite Pack (`suite.json`, `standing_brief.md`, `tasks/task_01.md`, `scenarios/task_01.json`).
- `reference/app/` - minimal test-only reference implementation (never snapshotted).
- `treatments/karvian_convention.md` - optional `--context` fact sheet for the `with-fact` arm (never snapshotted).
- `tests/test_conformance.py` - validates the suite and checks the reference implementation against smoke check and gate.

## Quick Commands

Validate offline (free, zero API calls):

```bash
agenttrial validate karvian-facts/suite
```

Run the conformance test (with `agenttrial` installed):

```bash
pytest karvian-facts/tests -v -s
```

Run the 2-arm `--context` A/B example (`--max-iters 1` so the gate does not leak expected answers):

```bash
agenttrial run \
  --suite karvian-facts/suite \
  --experiment-id karvian-facts-01 \
  --arm control \
  --arm-description "No fact sheet" \
  --runs-root ./runs \
  --agent direct_api \
  --base-url https://api.example.com/v1 \
  --model <model> \
  --api-key-env <ENV_VAR> \
  --max-iters 1

agenttrial run \
  --experiment-id karvian-facts-01 \
  --arm with-fact \
  --arm-description "Karvian Postal Convention fact sheet" \
  --runs-root ./runs \
  --agent direct_api \
  --base-url https://api.example.com/v1 \
  --model <model> \
  --api-key-env <ENV_VAR> \
  --context karvian-facts/treatments/karvian_convention.md \
  --max-iters 1
```
