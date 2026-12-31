# arena-duel-quiz-rewrite-v3

A **quiz duel of string rewriting puzzles** for the `arena-duel` blueprint (`answer_mode: program`): [`arena-duel-quiz-program-v1`](../arena-duel-quiz-program-v1/) with every template a variant of string rewriting, the one kind that separated models in its first games (3 of 4 puzzles; the other kinds 0 of 12, small samples). A match is 2 rounds (the first two templates), for quick tries. Every puzzle needs about 70 rewrites with rules that change by step number, and an answer that adds up something from every step.

The points are the same: the asker wins 3 when a fresh copy of it solves its puzzle and the other model does not, the other model wins 3 for the reverse, and the asker loses 1 both for a puzzle nobody solves and for one that both solve.

It measures mostly one skill, careful tracking of a state step by step, and nothing about knowledge or coding work. One match is one sample.

The one difference from [`arena-duel-quiz-rewrite-v1`](../arena-duel-quiz-rewrite-v1/): the asker is told not to work the steps out while writing, because its program computes the key. In the first games a model spent its whole token limit doing that and wrote no puzzle.

The one difference from [`arena-duel-quiz-rewrite-v2`](../arena-duel-quiz-rewrite-v2/): puzzles of about 70 rewrites instead of at least 80.
