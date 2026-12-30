# codebase-decay-b2b-retail-py-v1

The full 37-task version of the B2B retail supply-chain service. The same gate rule as the compact suite: every task re-runs all earlier hidden checks.

| | |
| --- | --- |
| Tasks | 37 tasks |
| Hidden scenarios | 73 hidden scenarios (68 active) |
| Blueprint | `python-dev-one-gate` (it runs the program in Python) |
| Guides to test as an arm | `guides/guided_v2_guide.md` and `guides/path_a_guide.md` |

## Run it

Install [agenttrial](https://github.com/hamednourhani/agenttrial/blob/main/docs/start/install.md), clone the [blueprints](https://github.com/hamednourhani/agenttrial-blueprints) next to this repository, and follow [Run one](../README.md#run-one) in the main README. This suite ships no `stub` arm, so a first real run costs money; to try your machine for free, use the example suite of the blueprint.

## Notes

- The agent never sees `files/checks/` (the hidden scenarios). They are only mounted for the gate.
- `files/settings/system.json` tells the smoke check and the gate which package and entry point to load.
- `INVARIANT_HOOK` in `files/settings/system.json` names an extra check (`hooks.py:check_ledger_invariants`). It works with the Python blueprint only.
- `agenttrial validate` checks the folder lists only, not the scenario files; the conformance tests in `tests/` run the reference solution against the hidden checks. Run them from this folder: `pytest codebase-decay-b2b-retail-py-v1/tests -v`.
