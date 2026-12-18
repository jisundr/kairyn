---
title: "AFK runs with skipped permissions only in a sandbox"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: medium
impact: high
review_by:
---

# AFK runs with skipped permissions only in a sandbox

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** afk.py runs every build session with `bypassPermissions` in a worktree on the host. Nothing checks for a sandbox or for credential files in `$HOME`, and no doc states the risk. Proposal: a `permission_mode:` line in afk.yml (default `auto`); readiness blocks `bypassPermissions` unless it finds a sandbox and no credentials. Source: `03 Playbooks/Agents/08 Sandboxing Coding Agents.md`, `03 Playbooks/Agents/04 Running an Agent Loop.md`.

**KB sync 2026-12-11:** run a scored check in a fresh sandbox, not the one the agent worked in, from a clean checkout with no future history (no later commits, remotes, other branches or stashes). Source: `03 Playbooks/Agents/08 Sandboxing Coding Agents.md`, Gates 17 and 18 (CS329Z P10-3).

**KB sync 2026-12-19:** an unattended run uses `--permission-mode dontAsk` with an allow list, or bypass only in a detected sandbox; each launch config states its mode.

# Log

2026-12-06T08:28:57Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact high proposed by the AI.
2026-12-06T22:30:54Z [triage] Kept: afk.py runs bypassPermissions on the host with no sandbox or credentials check, a real safety gap. Status triaged. Effort medium, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-11T01:47:33Z [note] KB sync note, owner approved.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
