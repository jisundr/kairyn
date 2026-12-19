---
title: "Line setup installs a syntax-check hook on written files"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-11
effort: low
impact: medium
review_by: 2027-03-19
---

# Line setup installs a syntax-check hook on written files

**Raw request:** From the knowledge-base sync of 2026-12-11 (KB d8c6269..4081a48), owner chose to capture

**Problem (AI draft):** A bad edit is found only when tests run, a step or more later. Proposal: line setup installs a PostToolUse hook on the file-writing tools that syntax-checks each written file and returns the file and line to the model when it fails. Relates to line-setup. Source: `03 Playbooks/Agents/04 Running an Agent Loop.md`, Gates 16 (CS329Z P17-2).

# Log

2026-12-11T01:47:05Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-18T23:58:09Z [triage] Parked: it is a line-setup default and line-setup waits for production-line-file. Status parked. Review by 2027-03-19. Decided by Jayson De los Reyes.
