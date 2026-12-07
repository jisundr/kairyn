---
task: 2026-12-06-gate-executable-config
stage: design
summary: "A BUILTIN_APPROVAL glob list in afk.py joins afk.yml approval: in the backstop; a hit blocks before gates until approve T<n>."
---

# Design: Flag agent edits to executable config

## Approach
Option A. A module constant `BUILTIN_APPROVAL` in `plugin/scripts/afk.py`, next to `DEFAULT_ESCAPES`, holds the R2 globs (R1, R2):
`.claude/settings.json`, `.claude/settings.local.json`, `.claude/hooks/**`, `.github/workflows/**`, `.githooks/**`, `.husky/**`, `**/Makefile`, `**/package.json`.
`backstop()` checks each changed path against the built-in globs first, then the afk.yml `approval:` globs (R5). It no longer returns early when afk.yml has no `approval:` (R1). The approval rule, the stop point (before gates, A2) and `approve_slice` do not change (R3, R4, D2). A built-in hit says `matches built-in` before its glob; an afk.yml hit says `matches` as today (R7, A4). `path_matches` already makes `**/` match the root, so `**/Makefile` matches `Makefile` and not `docs/Makefile.md` (R2, R6).
afk.yml cannot remove a built-in glob: the backstop reads `BUILTIN_APPROVAL` and never a config key for it (D3).
Docs: the `afk.py` docstring and this repo's `.harness/workflows/afk-run.md` name the built-in list (A3). The shipped copy `plugin/harness/.harness/workflows/afk-run.md` and `plugin/templates/afk.yml` do not change: a change to either needs paid evals and new release hashes (A3, D4). A change under `plugin/` needs a version bump: 0.26.2 to 0.26.3.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing, chosen) | `BUILTIN_APPROVAL` constant; `backstop()` checks it, then afk.yml `approval:`. | About 10 lines of Python, 5 tests, a stub mode. | Design does not mark these slices `(approval)`, so the stop comes after build, not before the slice (A2, accepted). |
| B | `config()` adds the built-in globs to the parsed `approval:` list. | About 5 lines. | Each reader of `approval:` gets them, with no way to tell a built-in glob in the message (R7 fails). |
| C | A new `config` review gate in `REVIEW_GATES` with its own check. | About 30 lines. | A second approval path next to the backstop; breaks D2 (reuse `backstop` and `approve_slice`). |

## Tasks
- T1: Tracer bullet: built-in list in the backstop. `BUILTIN_APPROVAL` in afk.py; `backstop()` checks it with no afk.yml `approval:` and names `built-in` in the block line. The stub gets an `exec_config` mode: the T2 code part also commits `.github/workflows/ci.yml`. Tests: a block at gates that names the path, the glob and the approve command; after `approve --slice T2` the run reaches review; R2 path matches and non-matches; afk.yml `approval:` with another glob still blocks on a built-in path and on its own glob; a good run with no listed path reaches review. Files: `plugin/scripts/afk.py`, `tests/stubs/claude`, `tests/test_afk.py`. Done: `uv run pytest tests/test_afk.py -k "slice4 or exec_config"` exits 0.
- T2: Docs and version. The afk.py docstring and `.harness/workflows/afk-run.md` (within its budget) name the built-in list; `harness_docs.py --write`; version 0.26.3 (0.26.2 went to PR #104). Files: `plugin/scripts/afk.py`, `.harness/workflows/afk-run.md`, `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `CLAUDE.md`. The idea commit changes `docs/backlog/`. after: T1. Done: `uv run pytest` and `claude plugin validate plugin` exit 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 a slice that changes `.github/workflows/ci.yml` blocks at gates with path, glob and approve command | T1 | pytest `test_exec_config_blocks_with_no_afk_yml_line`: stub mode `exec_config`; the STATE.md gates block line names `.github/workflows/ci.yml`, `matches built-in`, `.github/workflows/**` and `approve T2`. |
| AC2 after `approve --slice T<n>` the next run passes the backstop | T1 | pytest `test_exec_config_approve_lets_the_run_go_on`: approve T2, run again, `stage: review`, `status: blocked`. |
| AC3 the list matches each R2 path and not `src/app.py` or `docs/Makefile.md` | T1 | pytest `test_exec_config_builtin_globs`: `path_matches` against `BUILTIN_APPROVAL` for each path. |
| AC4 afk.yml `approval:` with another glob: built-in path still blocks; afk.yml glob blocks | T1 | pytest `test_exec_config_afk_yml_adds_but_does_not_replace`: two runs, one per case. |
| AC5 a run with no listed path reaches review with no approval | T1 | pytest `test_exec_config_no_listed_path_reaches_review`: good mode, no afk.yml `approval:`. |
| AC6 `uv run pytest` passes; old backstop tests pass unchanged | T2 | `uv run pytest`; `git diff origin/main -- tests/test_afk.py` shows only added lines. |

Approval: Jayson De los Reyes, 2026-12-07T00:16:33Z, "Approved the design (option A), keeping the shipped plugin/harness afk-run.md unchanged (owner, via the coordinator, 2026-12-07)"
