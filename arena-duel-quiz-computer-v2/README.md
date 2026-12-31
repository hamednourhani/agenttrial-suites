# arena-duel-quiz-computer-v2

A **quiz duel about a tiny computer that changes its own program**, for the `arena-duel` blueprint (`answer_mode: program`). The same points as [`arena-duel-quiz-rewrite-v3`](../arena-duel-quiz-rewrite-v3/): the asker's program prints the key, and the other model and a fresh copy of the asker solve the same text.

It is a second kind of puzzle beside string rewriting: a solver must follow the memory and the changing list of instructions for 70 steps and add up the first 4 cells after every one. It has one template, so every round uses it. A match is 2 rounds.

The one difference from [`arena-duel-quiz-computer-v1`](../arena-duel-quiz-computer-v1/): 70 steps and the sum of 4 cells, because at 40 steps and one cell both DeepSeek and Haiku solved every puzzle.
