---
title: "Side-effect skills are started only by a person"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: medium
impact: high
review_by:
---

# Side-effect skills are started only by a person

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** No kairyn skill sets `disable-model-invocation`. build (starts a paid AFK run), review (records the human merge decision), close (deletes the task folder) and release (tags) can all be started by Claude itself, and their descriptions invite it. Proposal: set the flag on review at least (impact high) and decide for build, close and release (impact medium); add a pytest lint; check that no stage flow needs Claude to start these skills. Needs trigger and flow evals. Source: `03 Playbooks/Agents/02 Writing Agent Instruction Files.md`.

# Log

2026-12-09T01:52:44Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact high proposed by the AI.
2026-12-10T01:24:28Z [triage] Kept: Needs trigger and flow evals. Status triaged. Effort medium, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
