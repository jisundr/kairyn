---
task: 2026-11-29-status-checklist
stage: grill
summary: "Grill of the status-checklist idea: show the owner what a kairyn task is doing, so they do not ask for status."
---

# Concept: Show a live checklist of task status

## Concept
kairyn shows the progress of the open task that changed last in the Claude Code task list, so the owner does not ask for status. The list has each stage done, current or waiting, the approval that waits on the owner, and in a build each slice with red or green. At each turn end, a Stop hook runs a kairyn script that works out the list from the task files and gives Claude the exact task calls when the shown list is out of date; a new or cleared session gets the whole list. During `/kairyn:build`, a watcher wakes the session only when a stage or slice changes. An opt-in `/kairyn:tasks` adds `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` to `.claude/settings.local.json` only, and a session start hint names it when the setting is missing.

## Decisions
- D1: The problem: the owner asks the agent for status again and again to see what a kairyn task is doing. `STATE.md` has the stage, what is done and what waits on the owner, but nothing shows it while they work. We know it improved when the owner sees the current status as a checklist without asking. (user accepted)
- D2: The owner looks at the checklist in the same Claude Code session where the task runs. Watching from another session stays with milestones. (user accepted)
- D3: The checklist shows kairyn task progress: each stage done, current or waiting, the approvals that wait on the owner, and in a build each slice `T<n>` with its red and green result. It does not show the steps inside one turn: Claude Code's to-do list shows them. (user accepted)
- D4: Withdrawn by D10. It was: the checklist shows in the Claude Code status line.
- D5: The checklist stays separate from milestones. It reads the task files directly. Milestones stays the feed for other sessions. (user accepted)
- D6: The checklist shows the open task that changed last, in full, and `+N more` for other open tasks. With no open task, it shows one line: `no open task`. (user accepted)
- D7: Withdrawn by D10. It was about the status line setup.
- D8: Withdrawn by D10. It was about the status line setup.
- D9: Withdrawn by D10. It was about the status line setup.
- D10: The checklist shows in the Claude Code task list (the task tools, `Ctrl+T`), not in the status line. kairyn writes no `statusLine` entry and ships no `/kairyn:statusline`. (user)
- D11: A Stop hook runs a kairyn script. The script works out the list from the task files and compares it with what it last gave this session. When they differ, it gives Claude the exact task calls. A new or cleared session gets the whole list. (user accepted)
- D12: An opt-in `/kairyn:tasks` adds `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` under `env` in `.claude/settings.local.json` and changes nothing else. A session start hint names the command when the setting is missing. (user accepted)
- D13: During a background `/kairyn:build`, a watcher with the Monitor tool wakes the session only when a stage or a slice changes. (user accepted)

## Terms
| Term | Meaning |
|---|---|
| status checklist | A list of task steps, each marked done, current or waiting. |
| task list | The Claude Code checklist that the task tools (`TaskCreate`, `TaskUpdate`) fill. |
| milestones | The existing `milestones.py` log that a first mate session streams (ADR 0017). |

## Open branches
- None for the grill. During `/kairyn:build`, the live `STATE.md` is in the build worktree: for design.

Approval: Jayson De los Reyes, 2026-11-29T08:08:48Z, "Yes, approved"
