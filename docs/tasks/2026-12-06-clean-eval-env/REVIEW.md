---
task: 2026-12-06-clean-eval-env
stage: review
summary: "All 11 criteria have evidence. F4 (STATE.md budget) and F1 (guard misses tuples and which) fixed after review; F2, F3 minor and open."
---

# Review: Clean eval sessions, pinned effort and recorded model ID

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 each eval path has a clean PATH (R1) | `tests/test_eval_clean.py`: `test_runner_claude_uses_clean_path`, `test_runner_claude_session_uses_clean_path`, `test_provider_milestones_catchup_uses_clean_path`, `test_provider_tasklist_sync_uses_clean_path`, `test_run_afk_uses_clean_path`, `test_product_setup_session_uses_clean_path`. BUILD.md T1, T2. |
| AC2 product keeps its fake tools (R1) | `test_product_env_keeps_fake_tools_only`, `test_product_session_uses_clean_path`. BUILD.md T2. |
| AC3 clean flags in each call (R2) | The same stub tests assert `CLEAN_FLAGS`; `test_clean_flags`, `test_afk_wrapper_adds_clean_flags_and_pins`. |
| AC4 guard catches a plain call (R3) | `test_guard_flags_plain_claude_call`, `test_guard_passes_evals_tree`. See F1. |
| AC5 AFK `--effort medium` (R4) | `tests/test_afk.py`: `test_afk_efforts_table_has_the_models_keys`, `test_afk_passes_effort_from_table`. BUILD.md T4. |
| AC6 project `effortLevel` (R10) | `test_afk_respects_project_effort` (parametrized), `test_afk_project_effort_reads_local_then_project`. |
| AC7 model IDs in AFK cost lines (R5) | `test_afk_cost_lines_name_models`. |
| AC8 eval effort and model defaults (R6, R7) | `test_claude_cmd_defaults_and_env`, `test_claude_cmd_keeps_an_explicit_model_once`. |
| AC9 model IDs and effort in `summary.md` (R8) | `tests/test_eval_run.py::test_cost_lines_name_models_and_effort`; the `test_*_records_models_and_effort` cases. BUILD.md T3. |
| AC10 no `CLAUDE_CODE_EFFORT_LEVEL` (R9) | `test_clean_env_drops_effort_env`, `test_afk_env_drops_effort_env`. |
| AC11 pytest and re-baseline (R1-R10) | `uv run pytest` in review: 2 failed, 1243 passed. Both failures are F4 (budget), not the code. Gate `testing` pass (GATES.md); STATE.md got its gates log line after that gate. Re-baseline: `evals/results/20261207T041124Z/summary.md` and `evals/results/20261207T042932Z/summary.md` (10 runs each; each cost line names `claude-opus-5-5`, `claude-sonnet-5-5` or `claude-haiku-5-5` and `effort medium`; $57.38). After 8321c0c: `evals/results/20261207T062255Z/summary.md` (afk_build 10/10, $3.62). Gate `evals` pass. Eval total $66.70 of the $105 cap. |

## Gates
- `accessibility`: not set.
- `performance`: not set.
- `observability`: not set.
- `security`: not set.

None failed. REQUIREMENTS.md says each of these is not applicable, except observability, which R5 and R8 cover.

Open from the build and gates:
- Eval `requirements` FAILs on quality only: `no_invention` mean 3.90 < 4 (run 20261207T042932Z). The owner chose to report it, not fix it.
- Evals `product` and `design` were not re-baselined (owner's choice).
- BUILD.md flags: two `# noqa` escape hatches at `.harness/workflows/afk-run.md:17`. Both are false positives: the line documents the `escape_hatches:` key and does not turn off a check.
- BUILD.md reviewer findings: Review 1 (no AC11 evidence) is closed by the STATE.md entry at 05:52:52Z and the paths above. Review 2: none.

## Risky files
- `evals/clean.py`: every eval session goes through it. A defect here changes every eval result and every re-baseline. `clean_env` shares one `bin/claude` link between parallel runs (the race fixed in 2e687a7).
- `plugin/scripts/afk.py`: shipped code. It decides `--effort` for each AFK session of each user, and reads the user's `.claude/settings*.json`.
- `evals/afk_claude.py`: it runs on `/usr/bin/python3` (3.9) and imports `clean.py`. A 3.10+ construct in `clean.py` breaks every AFK eval.

## Findings
- F4: `docs/tasks/2026-12-06-clean-eval-env/STATE.md` is over its budget: ~1522 tokens, budget 1500 (over by 22). `uv run pytest` now fails `tests/test_budgets.py::test_repo_files_are_within_budget` and `tests/test_python39.py::test_checkers_run_on_this_repo[budgets.py]`. HEAD (the gates commit) is already at ~1509 tokens; the `Review started.` line adds the rest. The long build entries (04:59:01Z, 05:52:52Z) use most of the space. Cut the log before merge; do not raise the budget.
- F1: The R3 guard (`clean.claude_calls`) finds only a list literal whose first element is the string `"claude"`. It does not find a tuple, a name, or an expression. `evals/afk_claude.py` now starts `[shutil.which("claude") or "claude", *args]`, which the guard does not see. That call is clean today (it adds `CLEAN_FLAGS` and gets its env from `clean_env` through afk.py), and DESIGN.md T2 allows it. But a new plain call in that form passes `test_guard_passes_evals_tree`. Minor.
- F2: `runner.claude_session` uses `env or clean_env()`. A caller that gives its own `env` skips the clean PATH, and the guard does not check the env. Each caller in the diff builds its env from `clean_env`, so nothing is wrong today. Minor.
- F3: `clean_env(work=None)` makes a temp folder for each process and never deletes it. Minor; there is one small folder per eval process.

No change is outside DESIGN.md. No test checks nothing.

## After review
- F4 fixed: STATE.md trimmed to 1326/1500 tokens. F1 fixed test-first: ffadca1 (red), e76135e (green). F2, F3 stay open (minor).
- F1 touched `evals/afk_claude.py`, so build, gates and review re-ran at the final hash: run 20261207T065647Z, all PASS, $6.69. `uv run pytest`: 1246 passed. Gate `evals` PASS.
- Eval total: $73.39 of the $105 cap. Not re-baselined by the owner's choice: `product`, `design`.

Decision: pending
