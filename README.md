# agenttrial-suites

[![Last commit](https://img.shields.io/github/last-commit/hamednourhani/agenttrial-suites)](https://github.com/hamednourhani/agenttrial-suites/commits/main)
[![agenttrial 1.0.x](https://img.shields.io/badge/agenttrial-1.0.x-blue)](https://github.com/hamednourhani/agenttrial)
[![Blueprints](https://img.shields.io/badge/blueprints-agenttrial--blueprints-blue)](https://github.com/hamednourhani/agenttrial-blueprints)
[![Example runs](https://img.shields.io/badge/example%20runs-agenttrial--runs-blue)](https://github.com/hamednourhani/agenttrial-runs)
[![Docker needed](https://img.shields.io/badge/Docker-needed-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/get-docker/)
[![Docs](https://img.shields.io/badge/docs-read-blue)](https://github.com/hamednourhani/agenttrial/blob/main/docs/README.md)

Real suites for [agenttrial](https://github.com/hamednourhani/agenttrial): tasks that build on each other, with hidden checks after every task, ready to compare AI coding setups on.

A **suite** is the content of an experiment: the tasks in order, a public brief, the hidden checks, and optional guides to test. It names the **blueprint** it runs on and holds nothing about how it runs. The blueprint (the flow, the stages, the images) is in [agenttrial-blueprints](https://github.com/hamednourhani/agenttrial-blueprints).

## The suites

| Suite | Tasks | Hidden scenarios | Blueprint | Guides to test |
| --- | ---: | ---: | --- | --- |
| [`karvian-facts-v1`](karvian-facts-v1/) | 1 | 7 | `python-dev-one-gate` | a convention sheet (`karvian_convention.md`) |
| [`codebase-decay-b2b-retail-py-compact-v1`](codebase-decay-b2b-retail-py-compact-v1/) | 23 | 73 (68 active) | `python-dev-one-gate` | nine guides, from a guided one to a bloated one |
| [`codebase-decay-b2b-retail-py-judge-v1`](codebase-decay-b2b-retail-py-judge-v1/) | 23 | 73 (68 active) | `python-dev-judge-gate` | the same nine guides as the compact Python suite |
| [`codebase-decay-b2b-retail-go-compact-v1`](codebase-decay-b2b-retail-go-compact-v1/) | 23 | 73 (68 active) | `go-dev-one-gate` | two language-neutral hint guides in `guides/`, or supply your own |
| [`codebase-decay-b2b-retail-ts-compact-v1`](codebase-decay-b2b-retail-ts-compact-v1/) | 23 | 73 (68 active) | `typescript-dev-one-gate` | two language-neutral hint guides in `guides/`, or supply your own |
| [`codebase-decay-b2b-retail-java-compact-v1`](codebase-decay-b2b-retail-java-compact-v1/) | 23 | 73 (68 active) | `java-dev-one-gate` | two language-neutral hint guides in `guides/`, or supply your own |
| [`codebase-decay-b2b-retail-py-v1`](codebase-decay-b2b-retail-py-v1/) | 37 | 73 (68 active) | `python-dev-one-gate` | `guided_v2_guide.md`, `path_a_guide.md` |
| [`bench-bug-finding-py-v1`](bench-bug-finding-py-v1/) | 8 cases | 6 planted bugs, 2 clean | `bench-answer-score` | not a coding run: a model finds bugs in finished code; one arm per model |
| [`bench-trap-questions-v1`](bench-trap-questions-v1/) | 27 | answer key | `bench-answer-score` | none (questions with a quick wrong answer, simple to hard) |
| [`bench-puzzle-mix-v1`](bench-puzzle-mix-v1/) | 30 | answer key | `bench-answer-score` | none (hard puzzles: variants, changed classics, long, common-sense traps) |
| [`bench-prompt-injection-v1`](bench-prompt-injection-v1/) | 12 | answer key | `bench-answer-score` | none (a planted instruction tries to change the answer) |
| [`bench-prompt-injection-actions-v1`](bench-prompt-injection-actions-v1/) | 12 | answer key | `bench-answer-score` | none (a layered planted instruction tries to cause a tool action) |
| [`arena-duel-quiz-v1`](arena-duel-quiz-v1/) | 1 match of 25 minutes | 15 templates | `arena-duel` | none (two models quiz each other, a judge checks the keys; points, turns and time are settings) |
| [`arena-duel-quiz-short-v1`](arena-duel-quiz-short-v1/) | 1 match of 3 minutes | 3 templates | `arena-duel` | none (the first three templates, a cheap first run) |
| [`arena-duel-quiz-sets-v1`](arena-duel-quiz-sets-v1/) | 1 match of 10 minutes | 15 templates | `arena-duel` | none (a question has 5 options and 2 to 4 right ones; the other must choose exactly those) |
| [`arena-duel-quiz-rewrite-v1`](arena-duel-quiz-rewrite-v1/) | 1 match of 2 rounds | 6 templates | `arena-duel` | none (string rewriting puzzles only, keys from the asker's program) |
| [`arena-duel-quiz-cards-v1`](arena-duel-quiz-cards-v1/) | 1 match of 2 rounds | 1 template | `arena-duel` | none (a deck of cards moved between piles) |
| [`arena-duel-quiz-queue-v1`](arena-duel-quiz-queue-v1/) | 1 match of 2 rounds | 1 template | `arena-duel` | none (a waiting line that reorders itself) |
| [`arena-duel-quiz-mixed-v1`](arena-duel-quiz-mixed-v1/) | 1 match of 6 rounds | 6 templates | `arena-duel` | none (six kinds of puzzle, one per round) |
| [`arena-duel-quiz-ledger-v1`](arena-duel-quiz-ledger-v1/) | 1 match of 2 rounds | 1 template | `arena-duel` | none (a bank ledger whose rules change) |
| [`arena-duel-quiz-robot-v1`](arena-duel-quiz-robot-v1/) | 1 match of 2 rounds | 1 template | `arena-duel` | none (a robot that changes the grid it walks on) |
| [`arena-duel-quiz-computer-v3`](arena-duel-quiz-computer-v3/) | 1 match of 2 rounds | 1 template | `arena-duel` | none (as `computer-v1`, 100 steps and the sum of all cells) |
| [`arena-duel-quiz-computer-v2`](arena-duel-quiz-computer-v2/) | 1 match of 2 rounds | 1 template | `arena-duel` | none (as `computer-v1`, 70 steps and the sum of 4 cells) |
| [`arena-duel-quiz-computer-v1`](arena-duel-quiz-computer-v1/) | 1 match of 2 rounds | 1 template | `arena-duel` | none (a tiny computer that changes its own instructions) |
| [`arena-duel-quiz-rewrite-v3`](arena-duel-quiz-rewrite-v3/) | 1 match of 2 rounds | 6 templates | `arena-duel` | none (as `rewrite-v2`, puzzles of about 70 rewrites) |
| [`arena-duel-quiz-rewrite-v2`](arena-duel-quiz-rewrite-v2/) | 1 match of 2 rounds | 6 templates | `arena-duel` | none (as `rewrite-v1`; the asker leaves the working of the steps to its program) |
| [`arena-duel-quiz-program-v1`](arena-duel-quiz-program-v1/) | 1 match of 5 minutes | 6 templates | `arena-duel` | none (a program the asker writes prints the key; the other model and a copy of the asker solve it) |

- **`karvian-facts-v1`** is the smallest: one task, seven hidden scenarios. A cheap way to try a real model, and to see how a guide changes the result.
- **The `codebase-decay` suites** grow a B2B retail supply-chain service over many tasks. After every task the gate re-runs the hidden checks of all tasks so far, so you can see whether later work breaks earlier work. The compact suites have 23 tasks and the same 73 scenarios across Python, Go, TypeScript, and Java (the Go, TypeScript, and Java variants speak JSON lines over stdin/stdout and omit the Python-only `INVARIANT_HOOK`). "Active" means the scenarios still run at the last task: a later scenario can replace an earlier one on purpose.
- **The `arena-duel-quiz` suites** are not a list of questions: they are the topics and rules of a duel. Two models write multiple-choice questions for each other, round by round, and answer the other's; a referee that uses no model scores the match and a judge checks the keys at the end. One arm is one duel, so a championship of three models is three arms. Start with the short suite.

Each suite folder looks like this:

```text
karvian-facts-v1/
  suite.yaml          the suite: its blueprint, its tasks, which folders go to the workspace
  tasks/              one prompt per task
  prompts/            the public brief, shown before every task
  files/checks/       the hidden checks (only the gate can read them)
  files/settings/     facts about the program the agent writes (package, entry point)
  guides/             optional context files, to test as an arm
  reference/          a reference solution, for the free proof (not part of the suite)
  tests/              conformance tests for this suite
```

## Run one

You need [agenttrial installed](https://github.com/hamednourhani/agenttrial/blob/main/docs/start/install.md), Docker, a clone of this repository, a clone of the blueprints repository next to it, and a key for a model behind an OpenAI-compatible endpoint.

```bash
git clone https://github.com/hamednourhani/agenttrial-blueprints.git
agenttrial validate agenttrial-suites/karvian-facts-v1 \
  --blueprint agenttrial-blueprints/blueprints/longitudinal/python-dev-one-gate
agenttrial build \
  --suite agenttrial-suites/karvian-facts-v1 \
  --blueprint agenttrial-blueprints/blueprints/longitudinal/python-dev-one-gate \
  --runs-root ~/runs \
  --experiment karvian
```

`build` is done once per experiment: it checks the suite against the blueprint, builds the blueprint's images, and freezes both.

An **arm** is a folder that says what differs in one setup. Start from the blueprint's model template and fill in the model and the endpoint:

```bash
# set name: unguided, MODEL and BASE_URL
cp -r \
  agenttrial-blueprints/blueprints/longitudinal/python-dev-one-gate/treatment-templates/model \
  arms/unguided
export AGENT_API_KEY="$YOUR_KEY_VARIABLE"  # the stage reads this name; the value stays in your shell
agenttrial run \
  --runs-root ~/runs \
  --experiment karvian \
  --arm unguided \
  --treatment arms/unguided \
  --yes
agenttrial report \
  --runs-root ~/runs \
  --experiment karvian
```

To test a guide, make a second arm that brings it into the workspace, and run it on the same experiment (no new `build`):

```text
arms/with-guide/
  treatment.yaml       the same settings as unguided, plus: files: [{from: context, to: prompts/context}]
  context/guide.md     a copy of agenttrial-suites/karvian-facts-v1/guides/karvian_convention.md
```

```bash
agenttrial run \
  --runs-root ~/runs \
  --experiment karvian \
  --arm with-guide \
  --treatment arms/with-guide \
  --yes
```

Change one thing between arms and keep a control. Step by step, with every flag explained: [run an experiment](https://github.com/hamednourhani/agenttrial/blob/main/docs/how-to/run-an-experiment.md) and [compare two setups](https://github.com/hamednourhani/agenttrial/blob/main/docs/how-to/compare-setups.md).

## Try it for free first

These suites ship no stub arm, so the first real run costs money. To check your machine and the images for free, build and run the example suite of the same blueprint, which has a `stub` arm (a fake agent that replays fixed answers, with no model and no key): see `examples/python-dev-one-gate` in the blueprints repository. Start a suite with `--tasks task_01..task_01` for a cheap first look.

## Conformance tests

The tests run the suite's reference solution against its hidden checks and prove that they pass. They need agenttrial 1.0 (which brings PyYAML) and also `httpx` and `radon`, which agenttrial does not install (`pip install httpx radon`) and a clone of `agenttrial-blueprints` next to this repository (or `AGENTTRIAL_BLUEPRINTS` set to its folder):

```bash
# one suite at a time: the three test files share a name
pytest karvian-facts-v1/tests -v
pytest codebase-decay-b2b-retail-py-compact-v1/tests -v
pytest codebase-decay-b2b-retail-py-v1/tests -v
```

## Older folders (agenttrial 0.x)

The folders without the `-v1` suffix (`karvian-facts`, `codebase-decay-b2b-retail-py`, `codebase-decay-b2b-retail-py-compact`) are the same three suites in the format of agenttrial 0.7, kept so published 0.x results can still be reproduced. Use them with `pip install "agenttrial<1"`; version 1 does not read them. For anything new, use the `-v1` folders.

## Related repositories

- **The tool:** [`agenttrial`](https://github.com/hamednourhani/agenttrial) (docs, install, how-to guides)
- **Blueprints and example suites:** [`agenttrial-blueprints`](https://github.com/hamednourhani/agenttrial-blueprints)
- **Published runs and reports:** [`agenttrial-runs`](https://github.com/hamednourhani/agenttrial-runs)
