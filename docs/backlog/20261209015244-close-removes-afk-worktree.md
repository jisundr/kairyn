---
title: "/kairyn:close removes the task's AFK worktree"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: low
impact: medium
review_by:
---

# /kairyn:close removes the task's AFK worktree

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** afk.py adds a worktree on `kairyn/<task>` and reuses it, but close.py never removes it, so worktrees pile up after merge. Proposal: close.py removes the task worktree when it is clean and its branch has merged, and otherwise prints one line; pytest cases. The report proposed impact low to medium. Related: parallel-slices (parked) would add more worktrees per task. Source: `03 Playbooks/Agents/05 Running Parallel Agents.md`.

# Log

2026-12-09T01:52:44Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact low proposed by the AI.
2026-12-10T01:24:27Z [triage] Kept: Worktrees pile up after merge. AFK safety batch. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
