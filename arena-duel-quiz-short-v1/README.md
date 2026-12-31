# arena-duel-quiz-short-v1

A short version of [`arena-duel-quiz-v1`](../arena-duel-quiz-v1/) for a first, cheap run of the `arena-duel` blueprint: the same rules, the first three templates (changed numbers of a famous puzzle, arithmetic in three steps, what does this Python code print), and a time limit of 180 seconds of model time (3 minutes) with no cap on the rounds, so the number of rounds depends on how fast the models answer.

The match works as in the [full suite](../arena-duel-quiz-v1/#how-a-match-works): a loop of rounds (both models ask and answer, a referee scores), the keys hidden from the answering stage, a judge that checks the keys at the end.

Use it to prove that two models and a judge can play, that the keys and the report look right, and what a match costs, before you spend a full match of 25 minutes. A round is 4 model calls, so a short match of a few rounds with models of the flash class should cost cents; read the `cost_seat_N` columns after the run to see.

```bash
agenttrial build \
  --suite agenttrial-suites/arena-duel-quiz-short-v1 \
  --blueprint agenttrial-blueprints/blueprints/arena/arena-duel \
  --runs-root ~/runs --experiment arena-short-01
```

Then make one arm per duel and run it exactly as in the [full suite](../arena-duel-quiz-v1/#run-a-duel). The three templates are copies of the first three of the full suite, and a test checks that they stay equal.

A few rounds are one sample of a very short match, so read the result as a smoke test, not as a ranking.

- **Blueprint:** [`arena-duel`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel) (release 0.7.0).
- **Example runs:** none yet.

Tests: `python -m pytest arena-duel-quiz-short-v1/tests`.
