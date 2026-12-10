---
title: "Model-upgrade audit of kairyn's own plugin instructions"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: medium
impact: medium
review_by: 2027-03-10
---

# Model-upgrade audit of kairyn's own plugin instructions

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB 8736297..d8c6269), owner chose to capture

**Problem (AI draft):** kairyn's stages, skills, agents and the installed CLAUDE.md block were written for older models and were never audited for lines a new model no longer needs. Proposal: run `/doctor prompt-audit plugin/` and `/skill-doctor`, cut one line per commit, gate each cut with evals and put the summary.md pass counts in each commit message; optionally run `harness-audit` on afk.py (needs CLI 2.1.335 or later). Dev repo only. Effort medium for the eval tokens. Source: `03 Playbooks/Agents/13 Auditing Instructions After a Model Upgrade.md`, topic `01 Topics/Context Unhobbling (Claude 5 Context Rules).md`.

# Log

2026-12-09T02:18:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
2026-12-10T01:24:29Z [triage] Parked: Costly in eval runs; do at the next model change. Status parked. Review by 2027-03-10. Decided by Jayson De los Reyes.
