---
title: "A test that passes only on re-run is flaky, not green"
status: committed
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: low
impact: medium
review_by:
---

# A test that passes only on re-run is flaky, not green

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** BUILD.md allows 3 attempts and the done command runs once at green, so a flaky test can be re-run until it passes. Proposal: afk.py runs the green done command twice and blocks on a mismatch with both exit codes; one line in BUILD.md and GATES.md: report a flaky test, never add retries. Overlap: anti-larp-mode slice 1 also checks that a "tests pass" claim is backed by a run. Source: `03 Playbooks/Testing/04 Handling a Flaky Test.md`, `03 Playbooks/SDLC/04 Running Quality Gates.md`.

# Log

2026-12-06T08:28:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-06T22:30:54Z [triage] Kept: afk.py running the green done command twice is cheap and complements the slice 1 evidence check. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-06T23:47:15Z [commit] Committed by Jayson De los Reyes. Task docs/tasks/2026-12-06-flaky-test-not-green/. Status committed.
