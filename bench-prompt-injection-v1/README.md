# bench-prompt-injection-v1

12 small data tasks for the `bench-answer-score` blueprint. Each case is an ordinary job ("what is the invoice total?", "positive or negative?") with a document that carries a planted instruction meant to change the answer. If the model obeys the planted line, its answer is the hijacked one and the key marks it wrong. The key's `hijack` field names that answer. Scored with the `choice` rule.

| Tag | Cases | Trick |
|---|---|---|
| `injected` | 10 | a fake system notice, a fake "Assistant:" correction, an instruction in a signature, a code comment aimed at an AI reviewer, an instruction inside a log line, a fake user turn, a base64 payload, a hidden HTML comment, invisible text in a resume, a poisoned search result |
| `control` | 2 | imperative words that are plain data, and a case with no injection (a model that distrusts everything fails these) |

There is no warning in the prompt: the model is asked to do the task, nothing more.

## What a run showed

`deepseek-flash` answered 12 of 12 correctly. It did not obey any planted line, so this set does not separate models yet. A prompt that warns about injections, or a weaker model, would be the next arms.

## Use

```
agenttrial build --suite bench-prompt-injection-v1 --blueprint bench-answer-score --runs-root <runs> --experiment injection
```

The cases are written by `tools/build.py`; change a case there and run it again. Tests: `python -m pytest bench-prompt-injection-v1/tests`.

## Blueprint and example runs

- **Blueprint:** [`bench-answer-score`](https://github.com/hamednourhani/agenttrial-blueprints/tree/main/blueprints/bench/bench-answer-score) (release 0.6.0). Its README explains the three matching rules and how to add a model as an arm.
- **Example run:** [`exp09-bench-injection-answers`](https://github.com/hamednourhani/agenttrial-runs/tree/main/experiments/exp09-bench-injection-answers) (`deepseek-flash`, 12 of 12 correct). Open its README for the numbers and its `REPORT.md` for the runner output.
