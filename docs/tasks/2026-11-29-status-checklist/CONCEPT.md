---
task: 2026-11-29-status-checklist
stage: grill
summary: "Grill of the status-checklist idea: show the owner what a kairyn task is doing, so they do not ask for status."
---

# Concept: Show a live checklist of task status

## Concept
Not confirmed yet.

## Decisions
- D1: The problem: the owner asks the agent for status again and again to see what a kairyn task is doing. `STATE.md` has the stage, what is done and what waits on the owner, but nothing shows it while they work. We know it improved when the owner sees the current status as a checklist without asking. (user accepted)
- D2: The owner looks at the checklist in the same Claude Code session where the task runs. Watching from another session stays with milestones. (user accepted)
- D3: The checklist shows kairyn task progress: each stage done, current or waiting, the approvals that wait on the owner, and in a build each slice `T<n>` with its red and green result. It does not show the steps inside one turn: Claude Code's to-do list shows them. (user accepted)
- D4: The checklist shows in the Claude Code status line, as a few short rows under the prompt. A one-time setup adds the `statusLine` entry. (user accepted)
- D5: The checklist stays separate from milestones. It reads the task files directly. Milestones stays the feed for other sessions. (user accepted)
- D6: The status line shows the open task that changed last, in full, and `+N more` for other open tasks. With no open task, it shows one line: `no open task`. (user accepted)
- Round 3 asks Q7 (how the setup works), Q8 (an existing status line) and Q9 (how often it refreshes).

## Terms
| Term | Meaning |
|---|---|
| status checklist | A list of task steps, each marked done, current or waiting. |
| milestones | The existing `milestones.py` log that a first mate session streams (ADR 0017). |

## Open branches
- The setup (Q7), an existing status line (Q8), the refresh (Q9): asked in round 3.
- During `/kairyn:build`, `afk.py` writes `STATE.md` in a worktree on `kairyn/<task>`. The checklist must read that copy. For design.

Approval: pending
