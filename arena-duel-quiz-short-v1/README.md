# arena-duel-quiz-short-v1

A three-round version of [`arena-duel-quiz-v1`](../arena-duel-quiz-v1/) for a first, cheap run of the `arena-duel` blueprint: the same rules, the first three templates (changed numbers of a famous puzzle, arithmetic in three steps, what does this Python code print), and a time limit of 300 seconds of model time.

Use it to prove that two models and a judge can play, that the keys and the report look right, and what a match costs, before you spend a full match of 12 rounds. A match has 6 questions and 6 answers, so with models of the flash class it costs cents.

```bash
agenttrial build \
  --suite agenttrial-suites/arena-duel-quiz-short-v1 \
  --blueprint agenttrial-blueprints/blueprints/arena/arena-duel \
  --runs-root ~/runs --experiment arena-short-01
```

Then make one arm per duel and run it exactly as in the [full suite](../arena-duel-quiz-v1/#run-a-duel). The three templates are copies of the first three of the full suite, and a test checks that they stay equal.

Three rounds is one sample of a very short match, so read the result as a smoke test, not as a ranking.

- **Blueprint:** [`arena-duel`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel) (release 0.7.0).
- **Example runs:** none yet.

Tests: `python -m pytest arena-duel-quiz-short-v1/tests`.
