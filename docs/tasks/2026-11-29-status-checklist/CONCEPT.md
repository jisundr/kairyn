---
task: 2026-11-29-status-checklist
stage: grill
summary: "Grill of the status-checklist idea: show the owner what a kairyn task is doing, so they do not ask for status."
---

# Concept: Show a live checklist of task status

## Concept
Not confirmed yet. The owner reopened where the checklist shows (D10). Round 4 asks what is still open.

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
- Round 4 asks Q10 (how the list stays in sync), Q11 (how the task tools turn on) and Q12 (updates during a build).

## Terms
| Term | Meaning |
|---|---|
| status checklist | A list of task steps, each marked done, current or waiting. |
| task list | The Claude Code checklist that the task tools (`TaskCreate`, `TaskUpdate`) fill. |
| milestones | The existing `milestones.py` log that a first mate session streams (ADR 0017). |

## Open branches
- How the list stays in sync (Q10), how the task tools turn on (Q11), updates during a build (Q12): asked in round 4.
- During `/kairyn:build`, `afk.py` writes `STATE.md` in a worktree on `kairyn/<task>`. The sync must read that copy.

Approval: pending
