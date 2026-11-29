---
task: 2026-11-29-status-checklist
stage: design
summary: "Option A: one script statusline.py prints the checklist; setup writes an inline launcher that finds the newest kairyn install. 4 slices."
---

# Design: Show a live checklist of task status

## Approach
Option A. A new `plugin/scripts/statusline.py` reads the status line JSON on stdin and prints the rows (R1-R8). `statusline.py setup` writes the entry (R9-R11), and a new `/kairyn:statusline` command runs it.
- Path (K1): the docs list no `statusLine` row for `${CLAUDE_PLUGIN_ROOT}`. An install is in `cache/<marketplace>/kairyn/<version>/`, and an update deletes the old folder after 14 days. So the entry is a short `python3 -c` launcher. At each run it takes the newest version folder under `cache/<marketplace>/kairyn/` that has no `.orphaned_at`, and runs its `statusline.py`. With no version folders (a `--plugin-dir` install), it runs the path from setup time. `claude-hud` uses the same scan.
- Width (K2): Claude Code sets `COLUMNS`. Each row is cut to `COLUMNS - 4` with `…`. Marks are one character: `✓` done or green, `▶` current, `·` waiting, `✗` red.
- Worktree (R2): `git -C <project_dir> rev-parse --git-common-dir`, then `<common>/kairyn/worktrees/<task>/docs/tasks/<task>/`, the path `afk.py` uses (`Run.wt`). If git fails, the script reads the home copy.
- Root: `workspace.project_dir` from stdin, else the current folder.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | One script; setup writes an inline launcher that scans the cache | 4 slices | The cache layout is from the docs, not a contract; tests use fake cache folders |
| B | Setup writes the full path of this version's script | 3 slices | The path breaks 14 days after an upgrade, and R10 blocks a rewrite |
| C | Setup copies a launcher to `${CLAUDE_PLUGIN_DATA}`, as `claude-hud` does | 4 slices | R11 forbids a write outside `.claude/settings.local.json` |

## Tasks
- T1: tracer bullet: the stage row. `statusline.py` reads stdin, finds open tasks, prints the stage row of the task with the latest `updated`, `+N more`, or `no open task`. A bad file gives fewer rows and exit 0. Files: `plugin/scripts/statusline.py` (new), `tests/test_statusline.py` (new). Done: `uv run pytest tests/test_statusline.py tests/test_python39.py` exits 0.
- T2: the waits row, the slices row, the worktree copy and the width cut. Waits: the task file with `Approval: pending` or `Decision: pending`, else the last log line. Slices: `T<n>` from `DESIGN.md` `## Tasks`, red and green from the `BUILD.md` table. Files: `plugin/scripts/statusline.py`, `tests/test_statusline.py`. after: T1. Done: `uv run pytest tests/test_statusline.py` exits 0.
- T3: `statusline.py setup --root <repo>`. It reads `statusLine` in user (`$CLAUDE_CONFIG_DIR` or `~/.claude`), project and local settings. None set: it adds the launcher and `refreshInterval: 10` to `.claude/settings.local.json`, keeps other keys and prints `ADDED`. A launcher test with two fake versions, the newer one with `.orphaned_at`, runs the older one. One set: it writes nothing and prints `SET: <file>` and the launcher line to pipe the status JSON into. Files: `plugin/scripts/statusline.py`, `tests/test_statusline.py`. after: T1. Done: `uv run pytest tests/test_statusline.py` exits 0.
- T4: the command and its release. The eval comes first: `evals/promptfoo/statusline.yaml` (new) with `statusline_adds` and `statusline_keeps`, in `evals/promptfoo/provider.py` and `evals/promptfoo/asserts.py`. Then `plugin/commands/statusline.md` (new) runs `setup` and reports its lines. Add the script to the `consumer install` job, name the command in `README.md`, and bump `plugin/.claude-plugin/plugin.json` to 0.23.0 (PR #85 takes 0.22.0). Files: as named, `.github/workflows/ci.yml`. after: T2, T3. Done: `uv run pytest && claude plugin validate plugin` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 newer task, `+1 more`, `no open task` | T1 | `tests/test_statusline.py`, fixture task folders |
| AC2 worktree copy wins | T2 | `tests/test_statusline.py`, a git repo with `<common>/kairyn/worktrees/<task>/` |
| AC3 blocked design: stage row and `DESIGN.md` named | T2 | `tests/test_statusline.py` |
| AC4 T1 green, T2 red, T3 waiting | T2 | `tests/test_statusline.py` |
| AC5 broken `STATE.md` exits 0, no traceback | T1 | `tests/test_statusline.py` |
| AC6 setup adds or keeps; one line when set | T3, T4 | `tests/test_statusline.py` with a fake `CLAUDE_CONFIG_DIR`; then `/run-evals statusline` |
| AC7 under 1 second on 20 task folders | T2 | `tests/test_statusline.py`, timed |
| AC8 plain `python3` 3.9 and 3.13 | T1, T4 | `tests/test_python39.py`; the `consumer install` CI job |

Approval: pending
