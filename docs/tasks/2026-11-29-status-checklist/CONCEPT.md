---
task: 2026-11-29-status-checklist
stage: grill
summary: "Grill of the status-checklist idea: show the owner what a kairyn task is doing, so they do not ask for status."
---

# Concept: Show a live checklist of task status

## Concept
kairyn shows the progress of a kairyn task as a checklist in the Claude Code status line, so the owner does not ask for status. It shows the open task that changed last: each stage done, current or waiting, the approvals that wait on the owner, and in a build each slice `T<n>` with red and green, plus `+N more` or `no open task`. It reads the task files directly, stays separate from milestones, and refreshes every 10 seconds and after each reply. An opt-in `/kairyn:statusline` command writes the `statusLine` entry only to `.claude/settings.local.json`; init does not change. If the user already has a status line, the command never replaces it and prints one line to add to their own script.

## Decisions
- D1: The problem: the owner asks the agent for status again and again to see what a kairyn task is doing. `STATE.md` has the stage, what is done and what waits on the owner, but nothing shows it while they work. We know it improved when the owner sees the current status as a checklist without asking. (user accepted)
- D2: The owner looks at the checklist in the same Claude Code session where the task runs. Watching from another session stays with milestones. (user accepted)
- D3: The checklist shows kairyn task progress: each stage done, current or waiting, the approvals that wait on the owner, and in a build each slice `T<n>` with its red and green result. It does not show the steps inside one turn: Claude Code's to-do list shows them. (user accepted)
- D4: The checklist shows in the Claude Code status line, as a few short rows under the prompt. A one-time setup adds the `statusLine` entry. (user accepted)
- D5: The checklist stays separate from milestones. It reads the task files directly. Milestones stays the feed for other sessions. (user accepted)
- D6: The status line shows the open task that changed last, in full, and `+N more` for other open tasks. With no open task, it shows one line: `no open task`. (user accepted)
- D7: An opt-in `/kairyn:statusline` command turns the checklist on. It writes the `statusLine` entry only to `.claude/settings.local.json`. Init does not change. (user accepted)
- D8: If a status line is already set, the command never replaces it. It stops and prints one line to add to the user's own status line script. (user accepted)
- D9: The status line refreshes every 10 seconds and after each reply, so changes show during a long build. (user accepted)

## Terms
| Term | Meaning |
|---|---|
| status checklist | A list of task steps, each marked done, current or waiting. |
| milestones | The existing `milestones.py` log that a first mate session streams (ADR 0017). |

## Open branches
- None for the grill.
- During `/kairyn:build`, `afk.py` writes `STATE.md` in a worktree on `kairyn/<task>`. The checklist must read that copy. This is for design, not an open question.

Approval: Jayson De los Reyes, 2026-11-29T07:33:47Z, "Yes, approved"
