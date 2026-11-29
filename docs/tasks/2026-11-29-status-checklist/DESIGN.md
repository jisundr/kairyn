---
task: 2026-11-29-status-checklist
stage: design
summary: "Option A: tasklist.py works out the task list; a Stop hook blocks once with the exact task calls; /kairyn:tasks; a build watcher. 4 slices."
---

# Design: Show a live checklist of task status

## Approach
Option A. A new `plugin/scripts/tasklist.py` works out the items from the task files (R1-R6, R10). Its `hook` command runs as a Stop hook (R7-R9). It records the items it gave in `.session/tasklist/<session_id>.json`, through `milestones.session_dir`, so git ignores it. When the items differ, it prints `{"decision": "block", "reason": ...}`. The reason lists creates in order, with `blockedBy` from the ids the creates return, and updates by subject. Each subject starts with `kairyn `, so the model finds an item with `TaskList`.
- Worktree (R2): `git -C <root> rev-parse --git-common-dir`, then `<common>/kairyn/worktrees/<task>/docs/tasks/<task>/`, the path in `afk.py` `Run.wt`. If git fails, it reads the home copy.
- afk sessions (R9): `afk.py` already sets `KAIRYN_MILESTONES=off` for its sessions, so `afk.py` does not change.
- Hint (R13): `tasklist.py hint` runs at SessionStart and prints `{"systemMessage": ...}`, which the user sees and Claude does not.
- The capture is in this change too: `docs/backlog/20261129071453-status-checklist.md`.
- Watcher (R14): `tasklist.py watch <task>` reads the items every 5 seconds. It prints one line when a stage or slice item changes, and ends when `status` is not `in-progress`.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | A Stop hook blocks once with the exact calls | 4 slices | The model can skip a call (K1); the eval measures it |
| B | A UserPromptSubmit hook adds the calls as context | 4 slices | The list moves only when the owner types, not at turn end or on a watcher wake |
| C | The script writes the task files under `~/.claude/tasks/` | 3 slices | The file format and a live refresh are not documented |

## Tasks
- T1: tracer bullet: stage items through the Stop hook. `tasklist.py` gives stage items for the open task with the latest `updated`. `hook` blocks once with the calls, records them per session, and does not block on the same items, `stop_hook_active` or `KAIRYN_MILESTONES=off`. A Stop entry in `hooks.json`. Tests use `tests/fixtures/hooks/stop.json`. Files: `plugin/scripts/tasklist.py` (new), `tests/test_tasklist.py` (new), `plugin/hooks/hooks.json`. Done: `uv run pytest tests/test_tasklist.py tests/test_python39.py` exits 0.
- T2: the waits item, slice items, the worktree copy, `+N more`, bad files and the 1 second test. Slices: `T<n>` and `after:` from `DESIGN.md` `## Tasks`, exits from the `BUILD.md` table. Files: `plugin/scripts/tasklist.py`, `tests/test_tasklist.py`. after: T1. Done: `uv run pytest tests/test_tasklist.py` exits 0.
- T3: `/kairyn:tasks` and the hint. The eval comes first: `evals/promptfoo/tasks.yaml` (new) with `tasks_adds`, `tasks_keeps` and `tasklist_sync`, in `evals/promptfoo/provider.py` and `evals/promptfoo/asserts.py`. `tasklist_sync` runs a session with the tools on and checks that its task calls match the script's items. Then `tasklist.py setup` and `hint`, `plugin/commands/tasks.md` (new), and a SessionStart entry in `hooks.json`. Files: as named, `plugin/scripts/tasklist.py`, `tests/test_tasklist.py`, `tests/test_skills.py`, `plugin/hooks/hooks.json`. after: T1. Done: `uv run pytest` exits 0.
- T4: the build watcher and the release. `tasklist.py watch`. One line in `plugin/skills/build/SKILL.md` starts it with Monitor, and `allowed-tools` adds `Monitor`. Name `/kairyn:tasks` in `README.md`, and cut three of its lines to stay in its budget. Add the script to the `consumer install` job in `.github/workflows/ci.yml`. Bump `plugin/.claude-plugin/plugin.json` to 0.23.0 (PR #85 takes 0.22.0). Files: as named, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `plugin/scripts/tasklist.py`, `tests/test_tasklist.py`. after: T2, T3. Done: `uv run pytest && claude plugin validate plugin` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 newer task and `+1 more`; no open task gives no items | T1, T2 | `tests/test_tasklist.py` |
| AC2 worktree copy wins | T2 | `tests/test_tasklist.py`, a git repo with `<common>/kairyn/worktrees/<task>/` |
| AC3 blocked design names `DESIGN.md` | T2 | `tests/test_tasklist.py` |
| AC4 T1 completed, T2 red, T3 pending blocked | T2 | `tests/test_tasklist.py` |
| AC5 block once; no block on same, active or `off`; new session creates all | T1 | `tests/test_tasklist.py` on `stop.json` |
| AC6 broken `STATE.md` exits 0 | T2 | `tests/test_tasklist.py` |
| AC7 `/kairyn:tasks` adds or keeps | T3 | `tests/test_tasklist.py`; `/run-evals tasks` (`tasks_adds`, `tasks_keeps`) |
| AC8 hint only with `.kairyn/` and no variable | T3 | `tests/test_tasklist.py` |
| AC9 watcher lines and end | T4 | `tests/test_tasklist.py` |
| AC10 a session applies the calls | T3 | `/run-evals tasks` (`tasklist_sync`) |
| AC11 under 1 second, `python3` 3.9 | T2, T4 | `tests/test_tasklist.py` timed; `tests/test_python39.py`; `consumer install` |

Approval: Jayson De los Reyes, 2026-11-29T08:08:48Z, "Yes, approved"
