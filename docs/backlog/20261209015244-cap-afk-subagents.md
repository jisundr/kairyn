---
title: "Cap subagents in unattended sessions"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: low
impact: low
review_by:
---

# Cap subagents in unattended sessions

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** AFK sessions have a budget cap and stage minutes but no limit on how many subagents run or how deep they nest. Proposal: set `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` and `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` in the afk.py session env (KB suggests 5 and 1), with a pytest case. The report proposed impact low to medium. Related: more-sessions-cost-more (parked). Source: `03 Playbooks/Agents/04 Running an Agent Loop.md`.

# Log

2026-12-09T01:52:44Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact low proposed by the AI.
2026-12-10T01:24:27Z [triage] Kept: Two env vars, cheap insurance. Do with afk-sandbox-check. Status triaged. Effort low, impact low confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
