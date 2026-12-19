---
title: "budgets.py counts what loads together"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-18
effort: low
impact: medium
review_by:
---

# budgets.py counts what loads together

**Raw request:** From the knowledge-base sync of 2026-12-19 (KB 4081a48..2e2e9e5), owner chose to capture

**Problem (AI draft):** budgets.py counts each file alone, but an always-loaded file loads with its @ imports and every unscoped .claude/rules/*.md file. Proposal: count an always-loaded file together with its @ imports and those rule files, so the budget matches the context it costs.

# Log

2026-12-18T23:34:12Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-18T23:58:09Z [triage] Kept: a script change that makes budgets match real context cost in user repos. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
