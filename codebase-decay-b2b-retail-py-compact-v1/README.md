# codebase-decay-b2b-retail-py-compact-v1

A B2B retail supply-chain service that grows over 23 tasks. After every task the gate re-runs the hidden checks of all tasks so far, so you can see whether later work breaks earlier work.

| | |
| --- | --- |
| Tasks | 23 tasks |
| Hidden scenarios | 73 hidden scenarios (68 active) |
| Blueprint | `python-dev-one-gate` (it runs the program in Python) |
| Guides to test as an arm | nine guides in `guides/`, from a guided one to a bloated one |

## Run it

Install [agenttrial](https://github.com/hamednourhani/agenttrial/blob/main/docs/start/install.md), clone the [blueprints](https://github.com/hamednourhani/agenttrial-blueprints) next to this repository, and follow [Run one](../README.md#run-one) in the main README. This suite ships no `stub` arm, so a first real run costs money; to try your machine for free, use the example suite of the blueprint.

## Notes

- The agent never sees `files/checks/` (the hidden scenarios). They are only mounted for the gate.
- `files/settings/system.json` tells the smoke check and the gate which package and entry point to load.
- `INVARIANT_HOOK` in `files/settings/system.json` names an extra check (`hooks.py:check_ledger_invariants`). It works with the Python blueprint only.
- `agenttrial validate` checks the folder lists only, not the scenario files; the conformance tests in `tests/` run the reference solution against the hidden checks. Run them from this folder: `pytest codebase-decay-b2b-retail-py-compact-v1/tests -v`.
