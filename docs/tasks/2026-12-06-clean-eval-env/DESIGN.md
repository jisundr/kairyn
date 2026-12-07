---
task: 2026-12-06-clean-eval-env
stage: design
summary: "Option A: one stdlib helper evals/clean.py builds every eval claude call; afk.py gets EFFORTS, a project effortLevel rule and model IDs in cost lines."
---

# Design: Clean eval sessions, pinned effort and recorded model ID

## Approach
Option A. One stdlib module, `evals/clean.py`, owns the clean PATH, the flags, `--model`, `--effort` and the env. Every eval path builds its `claude` call with it. An AST test in pytest finds any other `claude` call in `evals/`. `afk.py` adds `EFFORTS`, reads a project `effortLevel`, and names model IDs in its `Cost $` lines.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | `evals/clean.py`: `clean_env(work, extra_bins)`, `claude_cmd(*args)`; each path calls it. AST guard test. | About 150 lines in 8 files. | `afk_claude.py` runs on `/usr/bin/python3`: `clean.py` must stay 3.9 and stdlib. |
| B | The clean `bin/claude` is a script that adds the flags; each path passes only the env. | Fewer call-site edits. | Flags hide in a script; the guard can check the env only, not the flags. |

## Tasks
- T1: Tracer bullet. `evals/clean.py` (new): `SYSTEM_DIRS`, `CLEAN_FLAGS = ("--setting-sources", "project,local", "--strict-mcp-config")`, `clean_env(work=None, extra_bins=())` (bin with only `claude`, a temp folder per process when `work` is None; drops `CLAUDE_CODE_EFFORT_LEVEL`), `claude_cmd(*args)` (adds `CLEAN_FLAGS`, `--model` from `KAIRYN_MODEL` else `opus`, `--effort` from `KAIRYN_EFFORT` else `medium`). `runner.claude` and `runner.claude_session` use both; `runner.clean_env` stays as an alias. Files: `evals/clean.py` (new), `evals/runner.py`, `tests/test_eval_clean.py` (new), `tests/test_grill_checks.py`. Done: `uv run pytest tests/test_eval_clean.py tests/test_grill_checks.py` exits 0.
- T2: Other paths and guard. The two direct calls in `provider.py`, `make_product_folder` (`extra_bins=[bin_dir]`), `run_afk` (env), `afk_claude.py` (adds `CLEAN_FLAGS`; `KAIRYN_EFFORT` replaces `--effort` as `KAIRYN_MODEL` does). `clean.claude_calls(path)` lists `file:line` of each `"claude"` first element of a list outside `clean.py`; the test fails on any. Files: `evals/promptfoo/provider.py`, `evals/runner.py`, `evals/afk_fixtures.py`, `evals/afk_claude.py`, `evals/clean.py`, `tests/test_eval_clean.py`, `tests/test_milestones.py`. after: T1. Done: `uv run pytest tests/test_eval_clean.py` exits 0.
- T3: Model ID and effort in `summary.md`. Each `cost.jsonl` row gets `models` (the `modelUsage` keys) and `effort`. `run.cost_lines` adds `models <ids>; effort <levels>` per scenario. Files: `evals/runner.py`, `evals/promptfoo/provider.py`, `evals/afk_claude.py`, `evals/run.py`, `tests/test_eval_run.py`. after: T2. Done: `uv run pytest tests/test_eval_run.py tests/test_eval_clean.py` exits 0.
- T4: `afk.py`. `EFFORTS` with the `MODELS` keys, each `medium`. `project_effort(code)`: `effortLevel` from `.claude/settings.local.json`, else `.claude/settings.json`. If set, no `--effort`; else `--effort EFFORTS[stage]`. The env drops `CLAUDE_CODE_EFFORT_LEVEL`. Each session adds its `modelUsage` keys; the three `Cost $` lines add `Models: <id> (<effort>[, project setting])`. Files: `plugin/scripts/afk.py`, `tests/stubs/claude`, `tests/test_afk.py`. after: T1. Done: `uv run pytest tests/test_afk.py` exits 0.
- T5: Docs. `afk-run.md` (efforts), `testing-and-evals.md` (clean sessions, `KAIRYN_EFFORT`, summary fields); `harness_docs.py --write`. Files: `.harness/workflows/afk-run.md`, `.harness/workflows/testing-and-evals.md`, `.harness/README.md`, `.harness/workflows/running-stages.md` (gets afk-run.md's child-repo section, unchanged), `evals/README.md` (new; gets testing-and-evals.md's Adding an eval, unchanged), `.harness/budgets.yml` (a budget for it). after: T3, T4. Done: `uv run pytest` exits 0.
- T6: Version above 0.26.2, release hashes, manifest; backlog status and learnings from the task commits. Then the re-baseline: `/run-evals` with every eval but `product` and `design`, 10 runs, cap $105 (owner). Files: `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `.kairyn/.base/`, `docs/backlog/`, `.kairyn/learnings.md`, `tests/test_version_bump.py`. after: T5. Done: `uv run pytest` exits 0.
## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 each eval path clean PATH | T1, T2 | `test_<path>_uses_clean_path` with a stub `claude` that logs argv and env |
| AC2 product keeps fake tools | T2 | `test_product_env_keeps_fake_tools_only` |
| AC3 flags in each call | T1, T2 | same stub tests assert `CLEAN_FLAGS` |
| AC4 guard catches plain call | T2 | `test_guard_flags_plain_claude_call`, `test_guard_passes_evals_tree` |
| AC5 AFK `--effort medium` | T4 | `test_afk_passes_effort_from_table` |
| AC6 project `effortLevel` | T4 | `test_afk_respects_project_effort` |
| AC7 model IDs in cost lines | T4 | `test_afk_cost_lines_name_models` |
| AC8 eval effort and model defaults | T1 | `test_claude_cmd_defaults_and_env` |
| AC9 summary model and effort | T3 | `test_cost_lines_name_models_and_effort` |
| AC10 no `CLAUDE_CODE_EFFORT_LEVEL` | T1, T4 | `test_clean_env_drops_effort_env`, `test_afk_env_drops_effort_env` |
| AC11 pytest and re-baseline | T6 | `uv run pytest`; `/run-evals --all-evals` with every eval but `product` and `design`, read `summary.md` |

Approval: Jayson De los Reyes, 2026-12-07T00:20:07Z, "Design option A approved; re-baseline all evals except product and design, at 10 runs, cap $105 in total (owner, via the coordinator, 2026-12-07)"
