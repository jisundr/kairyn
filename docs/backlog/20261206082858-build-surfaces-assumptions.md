---
title: "The build prints its assumptions and risks for review"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: medium
impact: high
review_by: 2027-03-07
---

# The build prints its assumptions and risks for review

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** No step asks the build session what it assumed, traded off or sees as a risk, so the reviewer finds only what it looks for. Proposal: the code session ends with `ASSUMPTION:` and `RISK:` lines that afk.py copies into BUILD.md; review accepts, turns into a finding or names a test for each. Overlap: near anti-larp-mode slice 1 (evidence check), which checks claims, not assumptions. Source: `03 Playbooks/SDLC/03 Building a Task.md`, `03 Playbooks/Agents/04 Running an Agent Loop.md`, `03 Playbooks/SDLC/05 Reviewing and Merging a PR.md`.

# Log

2026-12-06T08:28:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact high proposed by the AI.
2026-12-06T22:30:54Z [triage] Parked: it overlaps the shipped evidence check and touches build output that anti-larp slice 2 agent_mode will change, review once slice 2 settles. Status parked. Review by 2027-03-07. Decided by Jayson De los Reyes.
