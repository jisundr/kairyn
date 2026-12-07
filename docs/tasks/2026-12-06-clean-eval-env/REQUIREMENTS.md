---
task: 2026-12-06-clean-eval-env
stage: requirements
summary: "Every eval session runs with a clean PATH and no user settings; afk.py pins effort per stage; AFK logs and eval summaries record model ID and effort."
---

# Requirements: Clean eval sessions, pinned effort and recorded model ID

## Problem statement
Eval sessions get the owner's PATH and user settings: tools (`rtk`, `graphify`), hooks, skills and the `model` setting can change results (eval run 20261206T084803Z). Only the grill eval uses `runner.clean_env` (PR #102). `afk.py` passes `--model opus` or `sonnet` with no `--effort`, so a default change in the CLI or a model changes every run, and no log names the model ID that answered.

## Scope
In: every eval path in `evals/` that starts `claude`, and a test that guards them. (D1, D2, D3)
In: an effort table in `afk.py`; model ID and effort in AFK cost log lines and in eval `summary.md`. (D4, D5, D6)
In: the harness docs for evals and the AFK run. (request)
In: one re-baseline run of all evals at 10 runs, after the owner sets a cap. (D8)
Out: a change to `MODELS` or to the effort values; a per-repo effort override in `afk.yml`; fixes for evals that fail in the re-baseline (reported, the owner decides).

## Requirements
- R1: The eval runner shall start every `claude` session with the PATH of `runner.clean_env`: one folder that holds only `claude`, a scenario's fake-tool folder when it has one, and the system folders. (D1)
- R2: The eval runner shall start every `claude` session with `--setting-sources project,local` and `--strict-mcp-config`. (D2, A1)
- R3: If a file in `evals/` starts `claude` without the helper that applies R1 and R2, `uv run pytest` shall fail and name the file and line. (D3)
- R4: `afk.py` shall hold an `EFFORTS` table with one level per `MODELS` key, each `medium`, and pass `--effort` from it to every session. (D4, D7)
- R10: Where the task worktree's `.claude/settings.local.json` or `.claude/settings.json` sets `effortLevel`, `afk.py` shall pass no `--effort` and log that level (local first). (owner)
- R5: When an AFK stage writes its `Cost $` log line, `afk.py` shall add each model ID from the `modelUsage` of that stage's sessions, with its effort. (D5, D7)
- R6: The eval runner shall pass `--effort` to every session, from `KAIRYN_EFFORT`, default `medium`. (D6, A2)
- R7: While `KAIRYN_MODEL` is not set, the eval runner shall pass `--model opus` to every session. (A3)
- R8: The eval `summary.md` shall show, per scenario, the model IDs that answered and the efforts, from each session's JSON. (D6)
- R9: The eval runner and `afk.py` shall remove `CLAUDE_CODE_EFFORT_LEVEL` from the session environment. (A4)

## Non-functional needs
- Accessibility: not applicable: no user interface.
- Performance: not applicable: no source states a need.
- Security: not applicable: keeping the owner's tools out is functional (R1, R2).
- Observability: AFK cost log lines and `summary.md` name model ID and effort (R5, R8). (D5, D6)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | These flags stand in for "an empty settings folder": an empty `CLAUDE_CONFIG_DIR` logs out. They keep the login and load no user CLAUDE.md, skill or MCP server; project settings (the close eval needs them) still load. | Jayson De los Reyes |
| A2 | assumption | Evals pin effort too (`medium`), so the summary records a known effort, not a guess. | Jayson De los Reyes |
| A3 | assumption | With no `KAIRYN_MODEL`, evals use the owner's `opus[1m]` setting today; without user settings they default to `opus`. | Jayson De los Reyes |
| A4 | assumption | `CLAUDE_CODE_EFFORT_LEVEL` beats `--effort`; the log would be wrong. | Jayson De los Reyes |
| A5 | assumption | Today's effort is `medium` per stage: no `--effort`, no `CLAUDE_CODE_EFFORT_LEVEL`, no `effortLevel` or `modelSettings` in settings; the CLI docs give Opus 5.5 and Sonnet 5.5 `medium`. `opus` and `sonnet` answer as `claude-opus-5-5` and `claude-sonnet-5-5`. | build |
| K1 | risk | The re-baseline can move pass rates: owner hooks and the `opus[1m]` setting no longer apply. | review |
| K2 | risk | Actual eval cost runs 20-60% over `summary.md` figures; stop at the owner's cap. | build |

## Acceptance criteria
- [ ] A pytest case shows each eval path (`runner.claude`, `runner.claude_session`, two calls in `provider.py`, `afk_claude.py`) starts a stub `claude` with no owner tool on PATH. (R1)
- [ ] A pytest case shows the product scenario keeps its fake `uv` and `agent-reach` and has no owner tool on PATH. (R1)
- [ ] The same stub cases show `--setting-sources project,local` and `--strict-mcp-config` in each argument list. (R2)
- [ ] A pytest case fails on a fixture file that starts `claude` with plain `subprocess`, and passes on `evals/` as it is. (R3)
- [ ] A pytest case shows each AFK session gets `--effort medium`, and `EFFORTS` has the keys of `MODELS`. (R4)
- [ ] A pytest case with `effortLevel: high` in project settings, then also `low` in local settings, shows no `--effort` and `high`, then `low`, in the cost line. (R10)
- [ ] A pytest case with a stub `modelUsage` shows the build, gates and review cost lines name `claude-opus-5-5` and `claude-sonnet-5-5` with `medium`. (R5)
- [ ] A pytest case shows `--effort` from `KAIRYN_EFFORT`, else `medium`, and `--model opus` with no `KAIRYN_MODEL`. (R6, R7)
- [ ] A pytest case shows `summary.md` lines with model IDs and effort per scenario. (R8)
- [ ] A pytest case shows no `CLAUDE_CODE_EFFORT_LEVEL` in eval and AFK session environments. (R9)
- [ ] `uv run pytest` passes; the re-baseline run of all evals at 10 runs has a `summary.md` that names `claude-opus-5-5` and `medium`. (R1-R10)

## Open questions and answers
- Q1: How was today's effort found? A: A5. (build)

Approval: Jayson De los Reyes, 2026-12-07T00:16:27Z, "Owner approved the requirements with A1-A4 confirmed, and changed K1: respect a project's own effortLevel (now R10)."
