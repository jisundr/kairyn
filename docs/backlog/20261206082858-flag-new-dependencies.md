---
title: "Flag new dependencies a build adds"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: medium
impact: medium
review_by: 2027-03-07
---

# Flag new dependencies a build adds

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** A package the build agent adds (possibly a hallucinated or look-alike name) reaches review as an ordinary diff line. Dependabot covers this repo's CI only, not a consumer's AFK run. Proposal: a built-in flag lists packages added in manifest and lockfile diffs; optionally block one DESIGN.md does not name. Source: `03 Playbooks/SDLC/04 Running Quality Gates.md`.

**KB sync 2026-12-19:** the reviewer reads the diff before the PR description; hard-coded URLs or keys and new dependencies are red flags.

# Log

2026-12-06T08:28:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
2026-12-06T22:30:54Z [triage] Parked: it reuses the gate-executable-config flag mechanism and needs a parser per manifest, do it after that one proves the mechanism. Status parked. Review by 2027-03-07. Decided by Jayson De los Reyes.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
