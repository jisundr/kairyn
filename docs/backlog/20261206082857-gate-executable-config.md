---
title: "Flag agent edits to executable config"
status: committed
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: low
impact: high
review_by:
---

# Flag agent edits to executable config

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** A build session can edit `.claude/settings*.json`, `.github/workflows/`, hooks, a Makefile or package.json scripts, and the edit reaches review like any other file. `approval:` in afk.yml is empty by default. Proposal: a built-in path list in afk.py (like the default escape hatches); a build commit that touches one is flagged or waits for a human, with script tests. Source: `03 Playbooks/SDLC/04 Running Quality Gates.md`, `03 Playbooks/Agents/08 Sandboxing Coding Agents.md`.

# Log

2026-12-06T08:28:57Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact high proposed by the AI.
2026-12-06T22:30:54Z [triage] Kept: a default path list in afk.py, like the default escape hatches, closes a review gap with script tests and no evals. Status triaged. Effort low, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-06T23:47:30Z [commit] Committed by Jayson De los Reyes. Task docs/tasks/2026-12-06-gate-executable-config/. Status committed.
