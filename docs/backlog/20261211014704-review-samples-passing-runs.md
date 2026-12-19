---
title: "AFK review samples passing runs for shortcuts"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-11
effort: medium
impact: high
review_by:
---

# AFK review samples passing runs for shortcuts

**Raw request:** From the knowledge-base sync of 2026-12-11 (KB d8c6269..4081a48), owner chose to capture

**Problem (AI draft):** Review reads failing runs, but a run can pass by a shortcut: reading git history, fetching a known fix, branching on test names, or editing harness or result files. Proposal: review samples passing AFK runs and reads their tool-call log for these shortcuts, and flags one even when every test passes. Source: `03 Playbooks/Agents/07 Running a Software Factory.md`, Signals to watch, passing runs read for how they passed (CS329Z P12-3).

**KB sync 2026-12-19:** log failed and denied tool calls (`PostToolUseFailure`, `PermissionDenied` hooks) as well as successful ones.

# Log

2026-12-11T01:47:04Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact high proposed by the AI.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
2026-12-18T23:58:08Z [triage] Kept: shortcut passes are the main AFK trust gap, start with a script scan of the tool-call log. Status triaged. Effort medium, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
