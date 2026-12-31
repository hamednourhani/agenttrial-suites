# arena-duel-quiz-computer-v1

A **quiz duel about a tiny computer that changes its own program**, for the `arena-duel` blueprint (`answer_mode: program`). The same points as [`arena-duel-quiz-rewrite-v3`](../arena-duel-quiz-rewrite-v3/): the asker's program prints the key, and the other model and a fresh copy of the asker solve the same text.

It is a second kind of puzzle beside string rewriting: a solver must follow the memory and the changing list of instructions for 40 steps and add up a value from every one. It has one template, so every round uses it. A match is 2 rounds.
