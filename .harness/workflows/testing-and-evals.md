---
title: Testing and evals
summary: "Tests versus evals, commands, thresholds, change-based selection and evidence."
read_when: "running, writing or interpreting tests or evals, or touching evals/"
load: on-demand
---

# Testing and evals

| | Tests (`tests/`) | Evals (`evals/`) |
|---|---|---|
| Result | Same every time | A pass rate over N runs |
| Cost | Under a second, free | Minutes and tokens per eval |
| Runs | Always | When dependencies changed |
| Command | `uv run pytest` | `/run-evals` |

## Tests

```bash
uv run pytest
```

No `claude` calls: `uv run pytest` fails on any eval `claude` call that skips `evals/clean.py`.

- A stub `claude` that picks its action from words breaks when prompts share one. Match a fixed marker.
- Test a new AFK path with one real run on a fixture built to hit it: stubs passed, a real run found defects.

## Evals

Evals use promptfoo (`npx`, pinned in `evals/run.py`), one `evals/promptfoo/<name>.yaml` each, tests repeated N times. Each repeat calls `provider.py`: one headless `claude` session in a fresh repo, evidence as JSON.

Every eval `claude` call goes through `evals/clean.py`: `--setting-sources project,local`, `--strict-mcp-config`, and a PATH of system dirs plus only `claude`. No user settings, hooks or MCP leak in. `asserts.py` checks it with `evals/checks.py` and a `claude` judge (1 to 5). `build`, `gates` and `review` evals run `afk.py` with `evals/afk_claude.py` as its `claude`, which keeps each transcript and cost.

Gates live only in `evals/promptfoo/<name>.yaml`: `metadata.min_pass_rate: {metric: fraction}` per metric, `score_gate` for the judge. `evals/run.py` fails a metric below its rate, rounded up: a 2-run smoke needs 2 of 2.

Judge gate: average 4 or more, none below 3. Plain language: max 1.0 ASD-STE100 violations per 100 words.

### Running only what changed

Each config's header names the plugin files it exercises:

```yaml
# depends: plugin/stages/REQUIREMENTS.md, plugin/templates/STATE.md
```

The selector skips an eval when their hash equals the one saved at its last pass (`evals/results/passed.json`, git-ignored).

```bash
/run-evals                   # evals whose dependencies changed, 10 runs
/run-evals init --runs 2     # a smoke: one eval, 2 runs
/run-evals --all-evals       # everything (a release)
/run-evals 20261123T035336Z  # report on a past run
```

`/run-evals` forks into `.claude/agents/eval-runner.md` (no Edit/Write), runs `evals/run.py` detached, returns failures and cost.

A hash is saved only when every metric passed at 10 runs. List every plugin file the eval uses in `# depends:`.

### Evidence and summary

Each run saves `<name>.json`, evidence and `summary.md` to `evals/results/<run-id>/`. Read them before claiming results.

`summary.md` ends with cost per scenario and a total, from each run's `cost.jsonl` (`total_cost_usd`, an estimate), naming the model IDs and effort per scenario from its `models` and `effort` fields. On `--resume` the cost is cumulative.

### Settings

`KAIRYN_EVAL_RUNS` (default 10), `KAIRYN_EVAL_CONCURRENCY` or `--concurrency` (4), `KAIRYN_MODEL` (default opus), `KAIRYN_JUDGE_MODEL`, `KAIRYN_EFFORT` (default medium). Never set `CLAUDE_CODE_EFFORT_LEVEL`: `evals/clean.py` passes `--effort`.

## Adding an eval

1. Write `evals/promptfoo/<name>.yaml`: `# depends:` header, thresholds, a `metric` per assertion.
2. Add a scenario function to `provider.py` and its checks to `asserts.py`.
3. Run it on current instructions; confirm it can fail.
4. The fixture must pass the repo's own checks. After adding a harness doc, run `harness_docs.py --write`.
5. Give an LLM judge every file the stage could read, or it scores true facts as invented.
6. An eval runs every scenario in its yaml file. Put a new scenario in its own file for the watch-it-fail run, then merge it. After moving an eval test, run it once before a release.

To lint a stage output by hand, import `evals/checks.py` with `evals` and `tests` on `sys.path`.
