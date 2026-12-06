---
title: "AFK runs with skipped permissions only in a sandbox"
status: inbox
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: medium
impact: high
review_by:
---

# AFK runs with skipped permissions only in a sandbox

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** afk.py runs every build session with `bypassPermissions` in a worktree on the host. Nothing checks for a sandbox or for credential files in `$HOME`, and no doc states the risk. Proposal: a `permission_mode:` line in afk.yml (default `auto`); readiness blocks `bypassPermissions` unless it finds a sandbox and no credentials. Source: `03 Playbooks/Agents/08 Sandboxing Coding Agents.md`, `03 Playbooks/Agents/04 Running an Agent Loop.md`.

# Log

2026-12-06T08:28:57Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact high proposed by the AI.
