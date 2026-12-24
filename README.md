# agenttrial-suites

Standalone benchmark Suite Packs for [agenttrial](https://github.com/hamednourhani/agenttrial).

## Layout

Each suite lives in its own self-contained folder with the pure runtime Suite Pack isolated under `suite/` (so `agenttrial run --suite <suite-name>/suite` snapshots only the runtime files, never `reference/`, `treatments/`, or `tests/`):

```text
agenttrial-suites/
├── README.md
├── .gitignore
└── codebase-decay-b2b-retail-py/
    ├── suite/              # pure runtime Suite Pack (--suite codebase-decay-b2b-retail-py/suite)
    │   ├── suite.json
    │   ├── standing_brief.md
    │   ├── hooks.py
    │   ├── tasks/
    │   └── scenarios/
    ├── reference/          # reference implementation (not snapshotted)
    │   └── b2b_retail/
    ├── treatments/         # optional --context guides (not snapshotted)
    │   └── path_a_guide.md
    └── tests/              # conformance & mutation tests for this suite
        ├── test_conformance.py
        └── test_mutations.py
```

## Usage

Validate a Suite Pack with `agenttrial`:

```bash
agenttrial validate codebase-decay-b2b-retail-py/suite
```

Run an experiment arm against a Suite Pack (for example, pointing `--suite` at `codebase-decay-b2b-retail-py/suite`):

```bash
agenttrial run \
  --suite codebase-decay-b2b-retail-py/suite \
  --experiment-id exp01-b2b-py \
  --arm unguided \
  --runs-root ./runs \
  --agent direct_api \
  --base-url https://api.example.com/v1 \
  --model <model> \
  --api-key-env <ENV_VAR> \
  --max-iters 10
```

Pass the optional treatment guide to a second arm with `--context codebase-decay-b2b-retail-py/treatments/path_a_guide.md`.

## Conformance & Mutation Tests

From an environment where `agenttrial` is installed (for example, using `uv run --project <path-to-agenttrial>`):

```bash
pytest codebase-decay-b2b-retail-py/tests -v -s
```
