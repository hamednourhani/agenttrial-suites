# karvian-facts-v1

The smallest suite: one question about invented postal facts. A cheap way to try a real model and to see how a guide changes the result.

| | |
| --- | --- |
| Tasks | 1 task |
| Hidden scenarios | 7 hidden scenarios |
| Blueprint | `python-dev-one-gate` (it runs the program in Python) |
| Guides to test as an arm | `guides/karvian_convention.md` |

## Run it

Install [agenttrial](https://github.com/hamednourhani/agenttrial/blob/main/docs/start/install.md), clone the [blueprints](https://github.com/hamednourhani/agenttrial-blueprints) next to this repository, and follow [Run one](../README.md#run-one) in the main README. This suite ships no `stub` arm, so a first real run costs money; to try your machine for free, use the example suite of the blueprint.

## Notes

- The agent never sees `files/checks/` (the hidden scenarios). They are only mounted for the gate.
- `files/settings/system.json` tells the smoke check and the gate which package and entry point to load.
- `agenttrial validate` checks the folder lists only, not the scenario files; the conformance tests in `tests/` run the reference solution against the hidden checks. Run them from this folder: `pytest karvian-facts-v1/tests -v`.
