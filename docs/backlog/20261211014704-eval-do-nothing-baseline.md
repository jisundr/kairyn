---
title: "Eval report shows a do-nothing score and a cheating attempt per task"
status: dropped
requester: "Jayson De los Reyes"
date: 2026-12-11
effort: low
impact: medium
review_by:
---

# Eval report shows a do-nothing score and a cheating attempt per task

**Raw request:** From the knowledge-base sync of 2026-12-11 (KB d8c6269..4081a48), owner chose to capture

**Problem (AI draft):** kairyn's eval summary shows pass counts with no floor, so a check that a do-nothing or cheating agent also passes looks like a real pass. Proposal: print a do-nothing agent's score beside each eval, and give every eval task a cheating attempt (delete the test, hard-code the answer) that must fail. Dev repo only. Source: `03 Playbooks/Agents/04 Running an Agent Loop.md`, Gates 9 and 12.

# Log

2026-12-11T01:47:04Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-18T23:58:08Z [triage] Dropped: the evals-first rule already makes each eval fail before the change, and a baseline per eval doubles eval cost. Status dropped. Decided by Jayson De los Reyes.
