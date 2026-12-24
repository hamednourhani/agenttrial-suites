# agenttrial-suites

Standalone benchmark Suite Packs for [agenttrial](https://github.com/hamednourhani/agenttrial).

## Layout

- `suites/b2b-retail-py/` - treatment-neutral `suite/v1` Suite Pack (37 cumulative tasks, `scenario/v1` black-box acceptance scenarios, and `hooks.py` ledger invariant hook).
- `treatments/b2b-retail-py/` - optional treatment prompt guides kept outside `suites/` so every Suite Pack remains treatment-neutral.
- `reference/b2b-retail-py/b2b_retail/` - reference implementation used strictly for suite conformance and mutation testing.
- `tests/` - suite conformance and mutation test suites run against `agenttrial`'s real `python_callable` smoke check and `python_subprocess` gate.

## Usage

Validate a Suite Pack with `agenttrial`:

```bash
agenttrial validate suites/b2b-retail-py
```

Run an experiment arm against a Suite Pack (for example, pointing `--suite` at `suites/b2b-retail-py`):

```bash
agenttrial run \
  --suite suites/b2b-retail-py \
  --experiment exp01-b2b-py \
  --arm baseline \
  --runs-root ./runs \
  --agent direct_api \
  --model <model> \
  --api-key-env <ENV_VAR>
```

## Conformance & Mutation Tests

From an environment where `agenttrial` is installed (for example, using `uv run --project <path-to-agenttrial>`):

```bash
pytest tests/test_b2b_retail_conformance.py -v
pytest tests/test_b2b_retail_mutations.py -v -s
```
