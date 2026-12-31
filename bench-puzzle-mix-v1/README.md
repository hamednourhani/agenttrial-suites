# bench-puzzle-mix-v1

30 hard puzzles for the `bench-answer-score` blueprint. One question per case, a short answer, scored with the `choice` rule (the reply `{"answer": "..."}` must equal the key, case ignored). No code and no files to read: this suite shows the same blueprint doing a very different job than bug finding.

| Cases | Tag | What |
|---|---|---|
| 1 to 3 | `variant` | A famous puzzle with changed numbers (bat and ball as notebook and pen, the lily pond with 4 patches, a calendar across a leap year). |
| 4 to 6 | `new` | Puzzles that are not famous (two dice with a condition, a round table, letters in two words). |
| 7 to 10 | `modified_classic` | A famous puzzle with one detail changed so the memorized answer is wrong (a boat that fits everything, the surgeon who is the father, a dead cat in the box, a kilogram against a pound). The idea comes from the Misguided Attention and Phantom Recall benchmarks. |
| 11 to 20 | `long` | Longer questions with a red herring and a bit of specific knowledge: time zones, chemistry, a chess castling rule, a musical interval, a recipe, Ash Wednesday, a leap-year date, compound interest, knights and knaves, free fall. |
| 21 to 30 | `brain` | Short common-sense traps in the categories of the BrainBench paper (an implicit physical constraint, the wrong vantage point, a dead device, a scope word, a default assumption, sarcasm, a negation, a closed time window, state tracking, a self-defeating action). The questions are original. |

Every key lists the quick wrong answer (`trap`) for people reading the misses; the blueprint does not use it. `tools/check_answers.py` recomputes every answer that can be computed.

## What a run showed

| Model | Answered | Correct |
|---|---|---|
| `deepseek-flash` | 30 of 30 | 30 |
| `gemini-3.8-flash` | 16 of 30 | 16 |

The Gemini arm was cut short: the provider answered `http 429` (too many requests) from case 17 on, so 14 cases have no answer. They are recorded as infrastructure errors and are not counted as wrong. Both models got every answered case right, so this set does not tell the two models apart. See the experiment in `agenttrial-runs` for the numbers and the reports.

## Use

```
agenttrial build --suite bench-puzzle-mix-v1 --blueprint bench-answer-score --runs-root <runs> --experiment puzzles
```

Then one arm per model, from the blueprint's `treatment-templates/model`. Tests: `python -m pytest bench-puzzle-mix-v1/tests`.

## Blueprint and example runs

- **Blueprint:** [`bench-answer-score`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/bench/bench-answer-score) (release 0.6.0). Its README explains the three matching rules and how to add a model as an arm.
- **Example run:** [`exp08-bench-puzzle-mix`](https://github.com/hamednourhani/agenttrial-runs/tree/main/experiments/exp08-bench-puzzle-mix) (`deepseek-flash` 30 of 30; `gemini-3.8-flash` 16 of 30 answered, the rest refused by the provider). Open its README for the numbers and its `REPORT.md` for the runner output.
