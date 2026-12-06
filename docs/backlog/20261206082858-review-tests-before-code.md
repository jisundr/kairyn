---
title: "A human can review the tests before the code is written"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: medium
impact: high
review_by:
---

# A human can review the tests before the code is written

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** A script checks the test commit for red then green, and the commits gate blocks later test edits, but the first person to read the tests is the merge reviewer, after the code exists. Proposal: opt-in `review_tests: true` in afk.yml stops the run after the test commits until an approve command; the code session also gets `--disallowedTools` on test paths. Source: `03 Playbooks/Testing/06 Test-First Development with Agents.md`.

# Log

2026-12-06T08:28:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact high proposed by the AI.
2026-12-06T22:30:54Z [triage] Kept: an opt-in stop after the test commits can reuse the existing approval slice stop and approve command. Status triaged. Effort medium, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
