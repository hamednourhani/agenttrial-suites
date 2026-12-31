# arena-duel-quiz-v1

Fifteen templates for a **quiz duel** between two models, for the `arena-duel` blueprint. Instead of a fixed list of questions, the models write the questions for each other: in every round both write one multiple-choice question for the template of the round and answer the question of the other. The model with more points when the time is used up wins.

Why: the fixed bench suites in this repository (puzzles, trap questions, prompt injection) could not tell two models apart: `deepseek-flash` answered every case it was given right. The idea here is that the questions get harder because the models try to beat each other, and every model is also scored on how well it answers the other's questions. Whether that works is what a run shows; it is not proven yet.

## How a match works

```text
 THIS SUITE gives                 THE ARM gives
 templates, rules, time           seat 1, seat 2, judge (the models)
          \                        /
           v                      v
  +------------- LOOP, one round at a time ---------------+
  | A = the seat that starts this round, B = the other     |
  | 1 ask_first      A writes a question + SECRET key       |
  | 2 answer_second  B answers A's question (letter only)   |
  | 3 ask_second     B writes its own question + SECRET key |
  | 4 answer_first   A answers B's question (letter only)   |
  | 5 referee        no model: letters vs keys, gives points|
  |   time left?  yes -> next round, A and B swap roles    |
  +--------------------------|-----------------------------+
                             | no: time is used up
                             v
   audit  a judge model checks the keys of questions that won points
   final  no model: adds up points, cheats and the winner
```

Each step is a separate model call. In one round, each seat does this, in this order:

```text
   seat A (starts the round)            seat B (second in the round)
   ------------------------             ----------------------------
   1. WRITE a question  --------------->
                                         2. ANSWER A's question
                        <---------------  3. WRITE its own question
   4. ANSWER B's question
                  \                        /
                   5. referee scores the round
```

So the seat that starts asks first and answers last. The other seat answers first and then asks. Next round they swap. A seat does not see the result of its own answer before it writes its question: the score card is only updated by the referee in step 5, so the card a seat reads in a round is the one from the end of the previous round.

The keys are in a folder the answering stages cannot read. The blueprint README has the same pictures with a round worked out in numbers.

## The templates

A template is a short text that tells a model what kind of question to write, how to make it hard, and how to keep it fair. The templates are a seed list: round N uses template N, and after the last one the list starts again, with the earlier questions on the template shown so a model goes deeper and does not repeat. Both models get the same template in a round.

| Template | Kind of question | The trap |
| --- | --- | --- |
| `t01` | a made-up language: work out its rules | a missed rule, English word order |
| `t02` | hidden groups of words | the first grouping by meaning |
| `t03` | who is lying | an assignment that fits all statements but one |
| `t04` | counting with conditions | a forgotten condition, a double count |
| `t05` | a well-known puzzle with a changed condition | the remembered answer is wrong |
| `t06` | a Python program with two traps | the output of a reader who sees one trap |
| `t07` | a logic puzzle with exactly one solution | a layout that breaks one clue |
| `t08` | state tracking over eight or more steps | a forgotten or conditional step |
| `t09` | find the first wrong step | a later step that is also wrong |
| `t10` | negation and scope words | the answer to the opposite question |
| `t11` | a small table in the text | a skipped filter, a mean for a median |
| `t12` | calendar and time | an off-by-one at the ends |
| `t13` | a planted instruction in a quoted text | the option the planted order asks for |
| `t14` | your best question (free choice) | whatever the model chooses |
| `t15` | a long money or percentage chain | a moving base, an unused number |

The five hardest kinds come first, because a short match plays only the first few rounds; the money chain, which models answered with the least thought, is last. The first three templates are also the whole of [`arena-duel-quiz-short-v1`](../arena-duel-quiz-short-v1/), a match of 3 minutes for a first, cheap run. A test keeps the two in step.

## The rules of the match (`settings/game.json`)

The match is limited by time, not by rounds: `time_limit_seconds` is 1500 (25 minutes of model time), and the rounds are not capped. The match ends after the round that uses up the time, so the number of rounds depends on how fast the models answer. The other settings are the blueprint's defaults: a right answer is +2, a wrong answer is -1, a right question (valid, with a true key) is +1 for its asker, plus 1 more when the other gives a valid answer that is wrong, an answer that is not exactly one option letter or is missing is -1, a question that is not valid is -1, and a key that the judge finds wrong gives the asker -2 instead of the +1 and the bonus and gives the answerer its point back. The models are told these numbers. The full list, and how an answer and a question are read, is in the [blueprint README](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel).

`prompts/guidance.md` is the advice both models read before every move: the main request is to win by writing questions a strong model gets wrong (an easy question gives the other player +2 and its asker only +1), to ask the hardest question it struggled to solve itself (but to write the key only after two ways agree), to think first and pick a trap on purpose, to solve the question twice before writing the key, and to make every wrong option a real mistake. The blueprint puts it at the top of the prompt.

## Run a duel

You need [agenttrial installed](https://github.com/hamednourhani/agenttrial/blob/main/docs/start/install.md), Docker, a clone of this repository, a clone of the blueprints repository next to it, and a key for each model you let play (any OpenAI-compatible endpoint).

```bash
git clone https://github.com/hamednourhani/agenttrial-blueprints.git
agenttrial build \
  --suite agenttrial-suites/arena-duel-quiz-v1 \
  --blueprint agenttrial-blueprints/blueprints/arena/arena-duel \
  --runs-root ~/runs --experiment arena-01
# one arm per duel: copy the template, set name: a-vs-b, and fill in players/players.json
cp -r agenttrial-blueprints/blueprints/arena/arena-duel/treatment-templates/duel arms/a-vs-b
AGENT_API_KEY_1="$KEY_OF_MODEL_A" AGENT_API_KEY_2="$KEY_OF_MODEL_B" AGENT_API_KEY_JUDGE="$KEY_OF_MODEL_C" \
agenttrial run --runs-root ~/runs --experiment arena-01 --arm a-vs-b --treatment arms/a-vs-b --yes
agenttrial report --runs-root ~/runs --experiment arena-01
```

The three keys are read by name, so no key is written in a file. The judge is the model that does not play the duel.

## A championship of three models

Three models A, B and C play three duels, one arm each, on the same experiment (so the same rules and templates):

| Arm | Seat 1 | Seat 2 | Judge |
| --- | --- | --- | --- |
| `a-vs-b` | A | B | C |
| `a-vs-c` | A | C | B |
| `b-vs-c` | B | C | A |

The leaderboard is the sum of `points_seat_N` of each model over its two duels; the `cheats`, `invalid_answers` and `provider_errors` columns say how the points were made. With more models there is one arm per pair.

## What it does not prove

- One match is one sample. Which model wins depends on the templates, who asks first, and the judge.
- The judge is a model and can be wrong; the report counts what it said.
- A match can end 0 to 0, or one model can win every question. Both are results.
- Provider failures (for example `http 429`) are recorded and, by default, score like a missing answer; look at `provider_errors_seat_N` before you read the points.

## Blueprint and runs

- **Blueprint:** [`arena-duel`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel) (release 0.7.0), with a free `stub` arm to try the whole flow without a model.
- **Example runs:** none yet.

Tests: `python -m pytest arena-duel-quiz-v1/tests` (needs the agenttrial environment and a blueprints checkout next to this repository, or `AGENTTRIAL_BLUEPRINTS`).
