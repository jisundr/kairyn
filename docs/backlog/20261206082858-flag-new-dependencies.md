---
title: "Flag new dependencies a build adds"
status: inbox
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: medium
impact: medium
review_by:
---

# Flag new dependencies a build adds

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** A package the build agent adds (possibly a hallucinated or look-alike name) reaches review as an ordinary diff line. Dependabot covers this repo's CI only, not a consumer's AFK run. Proposal: a built-in flag lists packages added in manifest and lockfile diffs; optionally block one DESIGN.md does not name. Source: `03 Playbooks/SDLC/04 Running Quality Gates.md`.

# Log

2026-12-06T08:28:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
