# agenttrial-suites

Standalone benchmark Suite Packs for [`agenttrial`](https://github.com/hamednourhani/agenttrial) ([PyPI](https://pypi.org/project/agenttrial/)).

## Published Suites

| Suite | Tasks | Active Scenarios | Language / Gate | Extras |
| --- | ---: | ---: | --- | --- |
| [`codebase-decay-b2b-retail-py`](codebase-decay-b2b-retail-py/) | `37` | `68` | Python (`python_subprocess`) | Reference implementation, treatment guide, conformance & mutation tests |
| [`codebase-decay-b2b-retail-py-compact`](codebase-decay-b2b-retail-py-compact/) | `23` | `68` | Python (`python_subprocess`) | Reference implementation, treatment guide (`guided_v2`), conformance & mutation tests |
| [`karvian-facts`](karvian-facts/) | `1` | `7` | Python (`python_subprocess`) | Minimal `--context` A/B example; reference implementation, fact-sheet treatment, conformance test |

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

Install `agenttrial` from PyPI (`Python 3.11+`):

```bash
pip install agenttrial      # or: pipx install agenttrial / uv tool install agenttrial
```

Validate a Suite Pack offline (free, zero API calls):

```bash
agenttrial validate codebase-decay-b2b-retail-py/suite
```

Run an experiment arm against a Suite Pack:

```bash
agenttrial run \
  --suite codebase-decay-b2b-retail-py/suite \
  --experiment-id exp01-b2b-py \
  --arm unguided \
  --runs-root ./runs \
  --agent direct_api \
  --base-url https://api.example.com/v1 \
  --model <model> \
  --api-key-env <ENV_VAR>
```

Pass the optional treatment guide to a second arm on the same `--experiment-id` (omitting `--suite` so both arms share the frozen snapshot):

```bash
agenttrial run \
  --experiment-id exp01-b2b-py \
  --arm guided \
  --runs-root ./runs \
  --agent direct_api \
  --base-url https://api.example.com/v1 \
  --model <model> \
  --api-key-env <ENV_VAR> \
  --context codebase-decay-b2b-retail-py/treatments/path_a_guide.md
```

## Flow-runner copies (`*-v1`)

The folders ending in `-v1` are the same three suites in the folder format of `agenttrial` 1.0 (a copy, made with the blueprint's `tools/migrate_0x_suite.py`; the originals above stay for 0.x). They use the `longitudinal-python` blueprint. Build its images once (`docker/build.sh` in an `agenttrial` clone), put an arm in a folder (a `treatment.yaml` that sets `MODEL` and `BASE_URL`, see the blueprint's `treatment-templates/model/`; a guide is a file the arm lists under `files:`), export the key under the name the stage lists, and run:

```bash
export AGENT_API_KEY="$YOUR_KEY_VARIABLE"
agenttrial run --runs-root ./runs --experiment exp01 --suite karvian-facts-v1 \
  --arm unguided --treatment arms/unguided --yes
```

Their conformance tests need the blueprint's programs folder: set `AGENTTRIAL_BLUEPRINT_PROGRAMS` to `<agenttrial clone>/blueprints/longitudinal-python/programs`.

## Conformance & Mutation Tests

With `agenttrial` installed in your active environment:

```bash
pytest codebase-decay-b2b-retail-py/tests -v -s
```

## Related Repositories

- **Runner:** [`agenttrial`](https://github.com/hamednourhani/agenttrial) ([PyPI](https://pypi.org/project/agenttrial/))
- **Published runs & reports:** [`agenttrial-runs`](https://github.com/hamednourhani/agenttrial-runs)
