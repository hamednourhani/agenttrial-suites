# arena-duel-quiz-queue-v1

A **quiz duel about a waiting line that reorders itself**, for the `arena-duel` blueprint (`answer_mode: program`). The same points as [`arena-duel-quiz-rewrite-v3`](../arena-duel-quiz-rewrite-v3/): the asker's program prints the key, and the other model and a fresh copy of the asker solve the same text.

A solver must follow a waiting line for 100 steps and add up a value from every one. It has one template, so every round uses it. A match is 2 rounds.
