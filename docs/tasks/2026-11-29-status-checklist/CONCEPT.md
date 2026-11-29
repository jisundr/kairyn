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
- Round 2 asks Q4 (where it shows), Q5 (milestones) and Q6 (which task).

## Terms
| Term | Meaning |
|---|---|
| status checklist | A list of task steps, each marked done, current or waiting. |
| milestones | The existing `milestones.py` log that a first mate session streams (ADR 0017). |

## Open branches
- Where the checklist shows (Q4), how it relates to milestones (Q5), which task it shows (Q6): asked in round 2.
- During `/kairyn:build`, `afk.py` writes `STATE.md` in a worktree on `kairyn/<task>`. The checklist must read that copy. For design.
- How a user repo turns it on: a plugin cannot set `statusLine`, and init never overwrites. After the surface.

Approval: pending
