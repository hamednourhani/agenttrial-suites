# arena-duel-quiz-program-v1

A **quiz duel of program puzzles** for the `arena-duel` blueprint (`answer_mode: program`), a match of 5 minutes of model time. In every round each model writes a puzzle and a Python program; what the program prints is the key. The other model and a fresh copy of the asker solve the same text without the program.

| Asker's copy | Other model | Points |
| --- | --- | --- |
| right | not right | asker +3 |
| not right | right | other model +3 |
| right | right | 0 (too easy) |
| not right | not right | asker -1 (too hard) |

Six templates, the ones that separated models first: rewriting a string, counting with conditions, an invented calculation, your best puzzle, a machine with state, a game played out. Build and run it like [`arena-duel-quiz-v1`](../arena-duel-quiz-v1/#run-a-duel).

One match is one sample. Who wins depends on the templates, the first asker and the judge.
