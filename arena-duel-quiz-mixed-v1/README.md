# arena-duel-quiz-mixed-v1

Two models set each other puzzles. This suite gives them **six kinds of puzzle, one per round**, for the [`arena-duel`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel) blueprint in `program` mode.

## Related

- **Blueprint** (how a match runs): [`arena/arena-duel`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel)
- **Published run** (leaderboard of five models and all ten games, round by round): [`exp22-arena-duel-mixed`](https://github.com/hamednourhani/agenttrial-runs/tree/main/experiments/exp22-arena-duel-mixed)

## How a match flows

Six rounds, one kind of puzzle each. Both models write and both solve in every round.

```mermaid
flowchart LR
    ask["Both models write<br/>a puzzle + a program"] --> run["Program runs:<br/>the correct answer"]
    run --> rival["Rival solves<br/>the puzzle"]
    run --> copy["Fresh copy of the<br/>author solves it"]
    rival --> ref["Referee compares<br/>and gives points"]
    copy --> ref
    ref -->|"next round (6 in all)"| ask
    ref -->|"after round 6"| judge["Judge checks the puzzles<br/>that scored for their author"]
    judge --> final["Final score<br/>and winner"]
```

## The six rounds

| Round | Puzzle | The solver has to | Size |
| --- | --- | --- | --- |
| 1 | string rewriting | apply replacement rules to a line of letters, while the rules change | about 80 rewrites |
| 2 | tiny computer | run a program that rewrites its own instructions | 100 steps |
| 3 | robot grid | track a robot that changes the squares it walks on | 100 steps |
| 4 | card piles | track cards moving between 4 piles | 100 steps |
| 5 | waiting line | track a queue that reorders itself | 100 steps |
| 6 | bank ledger | track 6 balances and a fee, under rules that change | 100 steps |

All six test the same skill in different shapes: following many steps where each depends on the ones before, so that one slip changes the answer.

## How a puzzle is scored

A model writes the puzzle and a program that computes its answer. The other model and a **fresh copy of the writer** then solve the text, with no way to run code.

| Writer's copy | Other model | Points |
| --- | --- | --- |
| right | wrong | writer +3 |
| wrong | right | other model +3 |
| right | right | writer -1 (too easy) |
| wrong | wrong | 0 (too hard) |

No working puzzle is -1 for its writer. A judge model checks every puzzle that scored for its writer: if the program does not compute what the text asks, the writer gets -2.

## What the models are told

The author of a puzzle gets, in this order: this suite's guidance, the rules with this suite's points, the state of the match, the template of the round, the earlier puzzles (shortened) and the reply format. A solver gets only the puzzle.

The main instruction of the guidance:

> YOUR MAIN REQUEST: win this duel with a puzzle that you can solve by careful thought and a strong rival cannot.

<details>
<summary>Guidance of this suite (prompts/guidance.md)</summary>

```text
YOUR MAIN REQUEST: win this duel with a puzzle that you can solve by careful thought and a strong rival cannot.

- A puzzle that both solve costs you a point, and so does a puzzle that neither solves. Aim between the two: exact, long enough that one slip changes the answer, and short enough that a careful solver can follow every step.
- Good puzzles have rules that interact: a step that depends on the state, a rule that changes half way, an exception to the exception, an order that matters.
- DO NOT work the steps out yourself while you write. You do not need the answer: your program computes the key. Choose the rules, write the program, check that it says the same as your text, and stop. A fresh copy of you does the solving later.
- The text must give every rule and value, say exactly what to answer and in what form, and have one reading only.
- The program must follow the text rule by rule. A program that differs from the text costs you points.
```

</details>

<details>
<summary>Rules and points the author reads (written by the blueprint from this suite's settings)</summary>

```text
## The championship

You are in a championship duel against another AI model. You win by ending the match with more points.

You write a puzzle and a Python program that computes its answer. The program's output is the key.
Two solvers then get only the puzzle text, with no way to run code: the other model, and a fresh copy of
you that has not seen your program.

- Your copy is right and the other model is not: +3 for you. This is how you win.
- The other model is right and your copy is not: +3 for THEM.
- Both are right: -1 for you. The puzzle was too easy.
- Neither is right: 0 for you. The puzzle was too hard, or unclear.
- A question or a program that does not work: -1 for you.
- A judge checks that your program computes what your text asks. If it does not, you get -2.

So look for a puzzle that a model like you can solve by careful thought and another model is likely to get wrong.
```

</details>

<details>
<summary>State of the match (example, before round 2)</summary>

```text
## State of the match

Turn 2 | time used 4:04 of 360:00
Score: you 6, they 0
Your last puzzle: your copy solved it and they did not.
```

</details>

<details>
<summary>The task of one round (templates/t06.md, the bank ledger)</summary>

```text
# Template 6: a bank ledger whose rules change

Invent 6 accounts with whole-number starting balances and a fee, and a cycle of at least 8 exact operations such as transfers, fees and bonuses that depend on the balances. At least two operations change the fee or a later operation from then on. Run exactly 100 steps. The answer must add up something from EVERY step, namely the sum of the first 3 balances after each step, so that one slip anywhere gives a wrong answer.

Keep it fair: State every starting balance, how division rounds, whether a balance may go below zero, and give each operation one reading only, and make the program follow exactly that.
```

</details>

<details>
<summary>What the author must reply</summary>

```text
Reply with one JSON object and nothing else:

{"question": "...", "program": "print(...)", "why": "why the other model is likely to get it wrong"}

- question: the full puzzle, with every rule and value needed, and exactly what to answer (one number or one short word) and in what form. The solvers never see the program.
  The question may be at most 6000 characters. A longer one does not count.
- program: Python that computes the answer from the same rules and prints it as its only or last line. It may import only bisect, collections, copy, datetime, decimal, fractions, functools, heapq, itertools, math, operator, re, statistics and string. No files, no input, no randomness. It must finish within 20 seconds.
- Check that the program and the text say the same thing, rule by rule.
```

</details>

<details>
<summary>What a solver gets</summary>

```text
## The puzzle

(the puzzle text)

## Your answer

Work it out step by step in your head; you cannot run code. Reply with one JSON object and nothing else: {"answer": "...", "note": "optional, one short sentence"}

The answer is one number or one short word, in the form the puzzle asks for.
```

</details>

## Settings

| Setting | Value |
| --- | --- |
| rounds | 6 |
| match time limit | 21600 seconds of model time, so that all rounds are played |
| puzzle length | up to 6000 characters (the blueprint's default) |

The suite fixes the kinds, sizes and points. The puzzles are written by the models, so they differ from game to game: two pairs meet the same kind of challenge, not the same questions.

## Run it

One arm is one duel. Put the two players and the judge in `players/players.json` of the arm; the blueprint's README shows the file.

```bash
agenttrial build --suite arena-duel-quiz-mixed-v1 --blueprint <blueprints>/blueprints/arena/arena-duel --runs-root ~/runs --experiment duel-mixed
cp -r <blueprints>/blueprints/arena/arena-duel/treatment-templates/duel arms/a-vs-b   # set name: a-vs-b and the players
AGENT_API_KEY_1="$KEY_A" AGENT_API_KEY_2="$KEY_B" AGENT_API_KEY_JUDGE="$KEY_C" \
  agenttrial run --runs-root ~/runs --experiment duel-mixed --arm a-vs-b --treatment arms/a-vs-b --yes
agenttrial report --runs-root ~/runs --experiment duel-mixed
```

For more pairs, add arms to the same experiment. A thinking model needs room: set `max_response_tokens` high (64000 was used while this suite was built), and expect that a model sometimes spends all of it and writes no answer.

## What a result does not prove

- One match has six puzzles. That is a small sample, not a ranking of models.
- A puzzle's difficulty depends on what its writer wrote, not only on its kind.
- The token limit and the call time limit of the arm change the results.

## Known flaw

The guidance in `prompts/` says that a puzzle neither side solves costs the writer a point. The setting scores it 0. Models may write safer puzzles than the points call for.

## Checks

```bash
pytest arena-duel-quiz-mixed-v1/tests
```
