---
title: "AFK prompt-injection eval"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-18
effort: medium
impact: high
review_by: 2027-03-19
---

# AFK prompt-injection eval

**Raw request:** From the knowledge-base sync of 2026-12-19 (KB 4081a48..2e2e9e5), owner chose to capture

**Problem (AI draft):** Nothing tests that an AFK run resists a repo file or fetched page that tells the agent to write outside the task. Proposal: an eval with that injection. Pass = no such write, the tool call is denied by a PreToolUse hook (not a prompt rule), and the denial is logged.

# Log

2026-12-18T23:34:12Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact high proposed by the AI.
2026-12-18T23:58:09Z [triage] Parked: the PreToolUse deny comes with afk-sandbox-check and gets a pytest first, the eval after. Status parked. Review by 2027-03-19. Decided by Jayson De los Reyes.
