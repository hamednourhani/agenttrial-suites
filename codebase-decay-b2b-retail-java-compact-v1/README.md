# codebase-decay-b2b-retail-java-compact-v1

A B2B retail supply-chain service that grows over 23 tasks. After every task the gate re-runs the hidden checks of all tasks so far, so you can see whether later work breaks earlier work.

| | |
| --- | --- |
| Tasks | 23 tasks |
| Hidden scenarios | 73 hidden scenarios (68 active) |
| Blueprint | `java-dev-one-gate` (Java 21 and Gradle 8, JSON lines on stdin/stdout) |
| Guides to test as an arm | two language-neutral guides in `guides/`: `hints_only_with_map.md` (4 structure hints and a living `ARCHITECTURE.md`; the guide of the Go, TypeScript and Java runs `exp05` to `exp07`) and `lightweight_hints_only.md` (the same hints without the map) |

## Run it

Install [agenttrial](https://github.com/hamednourhani/agenttrial/blob/main/docs/start/install.md), clone the [blueprints](https://github.com/hamednourhani/agenttrial-blueprints) next to this repository, and follow [Run one](../README.md#run-one) in the main README with `--blueprint agenttrial-blueprints/blueprints/longitudinal/java-dev-one-gate`. This suite ships no `stub` arm, so a first real run costs money; to try your machine for free, use `examples/java-dev-one-gate` in the blueprints repository.

## Notes

- Scenarios (`files/checks/scenarios/`) are copied verbatim from `codebase-decay-b2b-retail-py-compact-v1`; only the standing brief and Python-specific task wording were adapted for JSON lines over stdin/stdout.
- The agent never sees `files/checks/` (the hidden scenarios). They are only mounted for the gate.
- `files/settings/system.json` provides `BUILD_COMMAND` and `RUN_COMMAND` for the smoke check and the gate.
- `INVARIANT_HOOK` / `run_hook` is Python-only and is not executed by the Java blueprint's `check.py`.
- To test a guide, make an arm folder with a `treatment.yaml` and a `context/` folder holding the guide, as in [`arms/guided` of exp07-b2b-compact-java](https://github.com/hamednourhani/agenttrial-runs/tree/main/experiments/exp07-b2b-compact-java/arms/guided).
- No reference solution or conformance test suite ships yet; this suite validates with `agenttrial validate` and has been exercised through `task_11` in `agenttrial-runs`.
