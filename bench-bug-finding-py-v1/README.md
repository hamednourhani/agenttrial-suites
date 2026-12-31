# bench-bug-finding-py-v1

Can a model find a bug in code it did not write? Eight cases, one model answer per case, scored against a hidden key. Runs on the `bench-answer-score` blueprint of [agenttrial-blueprints](https://github.com/hamednourhani/agenttrial-blueprints), one arm per model.

| | |
| --- | --- |
| Cases | 8: six with one planted bug, two with none |
| Code | a finished Python package for the B2B retail spec (tasks 1 to 3 of `codebase-decay-b2b-retail-py-compact-v1`), about 1,270 lines; it passes the real gate unchanged |
| Bugs | four that a listed scenario catches (`listed`), two that no listed scenario catches (`off_list`) |
| Blueprint | `bench-answer-score` |

## What a case is

The model reads the spec of tasks 1 to 3, the ids of the 20 scenarios the program will be run against (names only, never the hidden inputs), and the package with line numbers. It answers with a list of findings: where the code is wrong, and which listed scenario would fail, if any. It is told that some programs have no defect.

| Tag | Meaning |
| --- | --- |
| `listed` | the real gate fails this case; a finding counts if it names one of those scenarios, or points within 3 lines of the planted line |
| `off_list` | the real gate passes this case, so the tests cannot see the bug; a finding counts only if it points within 3 lines of the planted line |
| `clean` | no bug; any finding is a false alarm |
| `easy`, `omission`, `off_by_one`, `strict_rule`, `validation`, `aliasing`, `refactored` | the kind of bug, for the per-tag columns of the report |

Which case holds which bug is in `bugs.json`, outside everything a run mounts, and the key is in `key/`, read only by the scorer.

## Building the cases (not part of a run)

```bash
python3 tools/build.py                       # cases/, tasks/, key/ and suite.yaml from base/ and bugs.json
python3 tools/verify_gate.py \
  --programs ../agenttrial-blueprints/blueprints/longitudinal/python-dev-judge-gate/programs \
  --checks codebase-decay-b2b-retail-py-compact-v1/files/checks   # run from this repository's root
```

`verify_gate.py` runs the real gate on every case and checks it says what `bugs.json` says: the clean cases pass, the off-list bugs pass (the tests do not see them), and each listed bug fails with exactly its scenario ids. That is what makes the key trustworthy. `tests/test_cases.py` checks that the built folders match `build.py`, that every key points at the planted line, and that nothing the model reads names a bug.

## Run it

Install [agenttrial](https://github.com/hamednourhani/agenttrial/blob/main/docs/start/install.md), clone the blueprints next to this repository, and build once:

```bash
agenttrial build \
  --suite bench-bug-finding-py-v1 \
  --blueprint ../agenttrial-blueprints/blueprints/bench/bench-answer-score \
  --runs-root ~/runs --experiment bug-bench
```

Then one arm per model: copy `treatment-templates/model` of the blueprint, fill in the model, endpoint and prices, `export AGENT_API_KEY=...` and `agenttrial run --runs-root ~/runs --experiment bug-bench --arm <model> --treatment <folder> --yes`. The report shows per model: `caught`, `missed`, `false_alarms`, `unmatched_findings` (look at these by hand: they may be a second real bug), `unreadable`, and the same per tag.

## Limits

- Eight cases show kinds of misses, not rates. To rank models, add more bugs to `bugs.json` (about 20 bugs and 10 clean) and rebuild.
- The bugs are ones a person thought of, planted in code a model wrote. A model that reads one big file well may do worse on a package split into many files.
- A finding that names a listed scenario counts as a catch even if its reason is thin. The result records whether each catch was by scenario or by location (`by` in the case's score).
