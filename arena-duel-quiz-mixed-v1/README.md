# arena-duel-quiz-mixed-v1

Two models set each other puzzles. This suite gives them **six kinds of puzzle, one per round**, for the [`arena-duel`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel) blueprint in `program` mode. The blueprint's README has the flow diagram.

## Related

- **Blueprint** (how a match runs): [`arena/arena-duel`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/arena/arena-duel)
- **Published run** (leaderboard of five models and all ten games, round by round): [`exp22-arena-duel-mixed`](https://github.com/hamednourhani/agenttrial-runs/tree/main/experiments/exp22-arena-duel-mixed)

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
