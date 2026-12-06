---
title: "A script flags vague words in acceptance criteria"
status: committed
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: low
impact: medium
review_by:
---

# A script flags vague words in acceptance criteria

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** The requirements stage asks for criteria a reviewer can verify, but nothing catches "fast", "easy", "intuitive" or "simple" in a criterion. Proposal: a script check in readiness and at requirements approval fails a criterion with a word from a small vague-word list unless it has a number or limit. Related: the eval-side STE check flags hedges, not vague words; hedge-words-in-backticks is parked. Source: `03 Playbooks/SDLC/01 Handling New Requirements.md`, `03 Playbooks/Testing/02 Writing a Test Plan.md`.

# Log

2026-12-06T08:28:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-06T22:30:54Z [triage] Kept: a small script check is cheap and differs from the parked hedge-words-in-backticks. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-06T23:47:33Z [commit] Committed by Jayson De los Reyes. Task docs/tasks/2026-12-06-vague-criteria-check/. Status committed.
