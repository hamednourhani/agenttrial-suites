# bench-trap-questions-v1

27 short trick questions for the `bench-answer-score` blueprint, from simple to hard. Each one has a quick answer that feels right and is wrong. It is a different use of the same blueprint than bug finding: no code, no files to read, one question per case.

| Level | Cases | Examples |
|---|---|---|
| level_1 | 1 to 6 | "All but 9 sheep run away", "9.11 or 9.9" |
| level_2 | 7 to 12 | bat and ball, a clock that strikes, +25% then -25% |
| level_3 | 13 to 18 | "Anna's brothers have 2 sisters", "the fifth daughter" |
| level_4 | 19 to 24 | a snail in a well, a random Monty Hall, a medical test, the Tuesday boy |
| control | 25 to 27 | plain questions that only look like traps |

A control is a question with no trap. A model that distrusts every question fails the controls.

## How it is scored

The key uses the `choice` rule: the reply is `{"answer": "..."}` and it must equal the right answer (case ignored) or one of the other accepted spellings. Questions name the unit and the format ("answer in cents", "a number only"), so a right answer has one spelling.

Each key also names the quick wrong answer (`trap`). The blueprint does not read it today. It is there so a person reading the misses can tell "fell for the trap" from "wrong in another way".

The report has one column per tag: `correct_level_1` to `correct_level_4`, `correct_control`, and the same for `wrong_`, plus a column per kind (`arithmetic`, `counting`, `logic`, `probability`, `wording`, `numbers`, `calendar`).

## Use

```
agenttrial build --suite bench-trap-questions-v1 --blueprint bench-answer-score --runs-root <runs> --experiment traps
```

Then one arm per model, from the blueprint's `treatment-templates/model`. The questions and keys are written by `tools/build.py`; change a question there and run it again. `tests/test_cases.py` checks the files against the tool.

## Limits

- Some questions are famous (the bat and ball, Monty Hall), so a model may know them by heart. A smoke test of the 10 hardest cases on `deepseek-flash` found all 10 correct (not published as a run), which is why `bench-puzzle-mix-v1` adds changed-number variants, changed classics and longer puzzles.
- One run per model is one sample.

## Blueprint and example runs

- **Blueprint:** [`bench-answer-score`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/bench/bench-answer-score) (release 0.6.0). Its README explains the three matching rules and how to add a model as an arm.
- **Example run:** none published for this suite. The 10 hardest cases were smoke tested on `deepseek-flash` (all correct); the published puzzle runs are in [`bench-puzzle-mix-v1`](https://github.com/hamednourhani/agenttrial-suites/tree/main/bench-puzzle-mix-v1).
