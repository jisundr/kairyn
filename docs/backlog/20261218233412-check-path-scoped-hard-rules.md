---
title: "Check flags hard rules in path-scoped rule files"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-18
effort: low
impact: medium
review_by:
---

# Check flags hard rules in path-scoped rule files

**Raw request:** From the knowledge-base sync of 2026-12-19 (KB 4081a48..2e2e9e5), owner chose to capture

**Problem (AI draft):** A path-scoped rule file (paths:) is only summarized after compaction, so a never, always or must line in it can be lost. Proposal: /kairyn:check flags such a line and says it belongs in root CLAUDE.md or a hook.

# Log

2026-12-18T23:34:12Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-18T23:58:09Z [triage] Kept: a script check, do it with hard-rules-map-to-hooks. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
