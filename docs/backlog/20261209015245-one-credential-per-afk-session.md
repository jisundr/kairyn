---
title: "One Claude credential per AFK session"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: low
impact: medium
review_by:
---

# One Claude credential per AFK session

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** afk.py passes the whole environment to its sessions. A stray `ANTHROPIC_API_KEY` silently replaces the subscription login and bills the API. Proposal: readiness warns or blocks when more than one credential variable is set, and afk.yml names the one to use; pytest only. The report proposed impact low to medium. Overlap: afk-sandbox-check (triaged); this could join it. Source: `03 Playbooks/Agents/08 Sandboxing Coding Agents.md`.

# Log

2026-12-09T01:52:45Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact low proposed by the AI.
2026-12-10T01:24:27Z [triage] Kept: A stray API key silently bills the API. Do with afk-sandbox-check. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
