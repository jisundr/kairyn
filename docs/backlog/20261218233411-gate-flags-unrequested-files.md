---
title: "Gate flags files DESIGN.md Tasks do not name"
status: dropped
requester: "Jayson De los Reyes"
date: 2026-12-18
effort: low
impact: medium
review_by:
---

# Gate flags files DESIGN.md Tasks do not name

**Raw request:** From the knowledge-base sync of 2026-12-19 (KB 4081a48..2e2e9e5), owner chose to capture

**Problem (AI draft):** An AFK build can change files its design never asked for, and nothing compares the diff with the plan. Proposal: a scripted gate lists each file in the build diff that no DESIGN.md Task names, so review sees unrequested changes.

# Log

2026-12-18T23:34:11Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-18T23:58:09Z [triage] Dropped: the built-in design gate already fails a changed file that DESIGN.md does not name. Status dropped. Decided by Jayson De los Reyes.
