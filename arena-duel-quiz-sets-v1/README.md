# arena-duel-quiz-sets-v1

A **quiz duel of sets** for the `arena-duel` blueprint, a match of 10 minutes of model time. It has the same fifteen templates and the same rules of points as [`arena-duel-quiz-v1`](../arena-duel-quiz-v1/), with one difference: a question has **five options, and two to four of them are right**. The other model must choose **all** the right options and no other. A missing option or an extra option makes the answer wrong, and there is nothing for a partly right answer.

Why: in the single-answer duels, strong models answered every question right, so the matches ended in a draw. A set is much harder to answer by luck (1 chance in 25, against 1 in 5), and a model has to judge each option on its own.

## One round, with an example

```text
 A asks: "Which of these Python programs print X?"  5 options, key A,C,E (hidden)
 B answers: "A, C, E"            -> exactly the set      -> B +2 (right answer), A +1 (good question)
 B answers: "A, C"              -> one option missing   -> B -1 (wrong), A +2 (good question + 1 bonus)
 B answers: "A, B, C, E"        -> one option extra     -> B -1 (wrong), A +2
 B answers: "A and C"           -> not a list of letters -> B -1 (bad format), A 0
 the judge finds A's key wrong  -> A -2 instead of its points, and B gets its -1 back
```

Then B asks its own question and A answers it. The next round, they swap who starts. The full picture of a match, and the stages, are in the [blueprint README](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel).

## The rules of the match (`settings/game.json`)

| Setting | Value | Meaning |
| --- | --- | --- |
| `time_limit_seconds` | 600 | 10 minutes of model time, the rounds are not capped; the match ends after the round that uses up the time |
| `answer_mode` | `many` | a key and an answer are sets of option letters |
| `correct` | `{"min": 2, "max": 4}` | a question must have two to four right options out of five |
| `shuffle_options` | `true` | the answerer sees the options in a fixed random order; without it the models put the true options first (in 26 of 28 keys of the first two games the letter A was right) and an answerer could guess by position |

All the other settings are the blueprint's defaults: right answer +2, wrong answer -1, a right question +1 for its asker (+1 more when the other gives a valid answer that is wrong), a format slip or no answer -1, a question that is not valid -1, a key that the judge finds wrong -2. The models are told these numbers.

`prompts/guidance.md` is the main request both models read first: win by writing questions that a strong model gets wrong, think first, solve the question twice before writing the key, and make each option clearly true or false. It is the guidance of `arena-duel-quiz-v1` with a paragraph about sets added. The fifteen templates are copies of those of `arena-duel-quiz-v1`, and a test keeps them equal.

## Run a duel

Follow [Run a duel in `arena-duel-quiz-v1`](../arena-duel-quiz-v1/#run-a-duel) and use this suite folder. One arm per duel; the judge is a model that does not play. The arm's `players/players.json` can set `max_response_tokens` (a model that thinks needs room) and `request_extra` (a provider's own thinking flag).

## What it does not prove

- One match is one sample. Who wins depends on the templates, the first asker, and the judge.
- A match can end in a draw. That is a result.
- A published run holds every question, its key and its reason (`sealed/`), because the keys are hidden only while the match is played.
- Provider failures (for example `http 429`) are recorded and score like a missing answer by default; look at `provider_errors_seat_N` before you read the points.

Tests: `python -m pytest arena-duel-quiz-sets-v1/tests` (needs the agenttrial environment and a blueprints checkout next to this repository, or `AGENTTRIAL_BLUEPRINTS`).
