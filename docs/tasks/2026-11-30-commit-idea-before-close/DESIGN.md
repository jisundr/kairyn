---
task: 2026-11-30-commit-idea-before-close
stage: design
summary: "Option A: a Stop hook runs backlog.py sync, which commits the source idea of each approved task; close.py warns on and keeps an uncommitted idea."
---

# Design: Close keeps an idea that was never committed

## Approach
Option A. A script makes the write, and a hook runs the script, so no model step can skip it (R7, K1). The model writes the approval line with Edit, Write or Bash (`_approval.md`). A `PostToolUse` hook on Edit and Write misses a Bash write. The `Stop` hook runs after every turn, whatever tool wrote the line. `tasklist.py hook` already runs there. `backlog.py sync` reads each `docs/tasks/*/REQUIREMENTS.md`. For each one with an approval line, it commits the source idea (R1-R4). Sync is idempotent: a committed idea is not changed (R3). The close warning is in `close.py` (R5). `CLOSE.md` step 6 names the new line (R6). No stage instruction other than that one clause changes, so plain pytest covers the change (K2).

Source idea (A1): the idea the `Idea: docs/backlog/<file>` line in `STATE.md` names, else an idea that links `tasks/<task>/`, else the idea whose file slug is the task slug. Close uses the same match.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | `backlog.py sync` (new subcommand) run by the `Stop` hook in `plugin/hooks/hooks.json`; `close.py` prints `UNCOMMITTED:`; one clause in `CLOSE.md` | 2 scripts, 1 hook entry, 1 stage clause; pytest only | Commit happens at the end of the approval turn, not at the write. A session with plugin hooks off never syncs; close still warns (R5). |
| B | `PostToolUse` hook on Edit and Write only | Same files | Misses an approval written with Bash (sed, heredoc) |
| C | `_approval.md` tells the model to run `backlog.py commit-source` | 1 script, 2 stage edits, a promptfoo eval (approval sets) | The model can skip it (K1); evals cost tokens |

## Tasks
- T1: Tracer: `backlog.py sync [--root]` finds each task with an approved `REQUIREMENTS.md`, finds its source idea, and sets `inbox`, `triaged` or `parked` to `committed` with a `[commit]` log line (`Committed by <approver> at requirements approval. Task docs/tasks/<task>/.`) and no README row. It prints one line per changed idea, and nothing else. `committed` and `dropped` ideas stay byte-for-byte. Files: `plugin/scripts/backlog.py`, `tests/test_backlog.py`. Done: `uv run pytest tests/test_backlog.py` exits 0.
- T2: `backlog.py hook` reads the Stop hook JSON on stdin, runs sync, and never fails the turn (errors exit 0, as `tasklist.py hook`). Skip on `stop_hook_active`. Add the entry to the `Stop` hooks in `plugin/hooks/hooks.json`. Files: `plugin/scripts/backlog.py`, `plugin/hooks/hooks.json`, `tests/test_backlog.py`. after: T1. Done: `uv run pytest tests/test_backlog.py && claude plugin validate plugin` exits 0.
- T3: `close.py close` prints `UNCOMMITTED: <file> belongs to <task> but has status <status>; not deleted. Commit or delete it by hand` for each matching idea that is not `committed` or `dropped` (same match as T1). It deletes nothing new. `CLOSE.md` step 6 adds "each `UNCOMMITTED:` an idea to commit or delete by hand" (plugin and `.kairyn/` copies). Files: `plugin/scripts/close.py`, `plugin/stages/CLOSE.md`, `.kairyn/stages/CLOSE.md`, `tests/test_close.py`. after: T1. Done: `uv run pytest tests/test_close.py` exits 0.
- T4: Version bump (0.24.x, the next free one on rebase), `release_hashes.py --write`, `upgrade.py --root .`, the `backlog` stage Output line names sync, and the harness docs (`harness_docs.py --write`). Files: `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `plugin/stages/BACKLOG.md`, `.kairyn/stages/BACKLOG.md`, `.kairyn/manifest.json`. after: T2, T3. Done: `uv run pytest` exits 0.

The build also changed `.harness/workflows/task-lifecycle.md` and `plugin/harness/.harness/workflows/task-lifecycle.md` (T4, the workflow doc), `evals/promptfoo/close.yaml` (close.py now imports backlog.py), and this repo's own `.kairyn/` (`manifest.json`, `.base/`, upgrade to 0.24.1, T4). `BACKLOG.md` did not change: it is at its budget, and the `backlog.py` docstring names sync. Added at review.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 STATE.md names a triaged idea; approval commits it with a [commit] line, no README row | T1 | `test_backlog.py`: sync on a fixture task with an approved REQUIREMENTS.md |
| AC2 inbox and parked ideas matched by link or slug commit the same way | T1 | `test_backlog.py`: parametrized inbox/parked, link/slug |
| AC3 committed idea unchanged; dropped unchanged; no idea, no change; pending approval, no change | T1 | `test_backlog.py`: byte compare before and after sync |
| AC4 close keeps a matching triaged idea and prints one UNCOMMITTED line | T3 | `test_close.py`: new case |
| AC5 close deletes a committed idea with no UNCOMMITTED line | T3 | `test_close.py`: existing delete case asserts no UNCOMMITTED |
| AC6 CLOSE.md tells the stage to report the line | T3 | `test_close.py` or `test_static.py`: both CLOSE.md copies name `UNCOMMITTED:` |
| AC7 the write is a plugin/scripts script run by a hook | T2 | `test_backlog.py`: hooks.json Stop runs `backlog.py hook`; hook JSON on stdin commits the idea; bad stdin exits 0 |
| AC8 uv run pytest passes | T4 | `uv run pytest` |

Approval: Jayson De los Reyes, 2026-11-30T13:20:14Z, "Approve"
