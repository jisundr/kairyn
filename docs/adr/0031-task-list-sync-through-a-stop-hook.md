# 31. The status checklist syncs to the task list through a Stop hook

Date: 2026-11-29

## Status
Accepted

## Context
Task 2026-11-29-status-checklist. The owner asked for status again and again to see what a kairyn task does. The first design put a checklist in the Claude Code status line. The owner then chose the task list instead and dropped the status line (D10). A hook cannot create or update tasks: only the model can, with `TaskCreate` and `TaskUpdate`. On the newest models the task tools are off unless `CLAUDE_CODE_ENABLE_TODO_TOOLS=1`.

## Decision
- `tasklist.py` works out the items of the open task that changed last: stages, a "waits on you" item, build slices and `+N more` (D3, D6).
- A Stop hook compares the items with the last ones it gave the session. When they differ, it blocks the stop once with the exact task calls. The model only applies them (D11, option A). A UserPromptSubmit hook (B) moves the list only when the owner types. Writing task files directly (C) uses an undocumented format.
- The hook does nothing unless the variable is `1`, in afk.py sessions, or when `stop_hook_active` is true.
- `/kairyn:tasks` writes the variable only to `.claude/settings.local.json`. A SessionStart hint names it (D12).
- During `/kairyn:build`, a Monitor watcher wakes the session only on stage or slice changes (D13).

## Consequences
- A skipped call leaves the list stale until the next change (K1). The `tasklist_sync` eval passed 10/10.
- A first full sync on Opus 5.5 costs about $0.39 a session.
- A slice in progress shows as pending: `afk.py` writes a `BUILD.md` row only when a slice is green.
- No stage file changes, so no stage eval reruns.
