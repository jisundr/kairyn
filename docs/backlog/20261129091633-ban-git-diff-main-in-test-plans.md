---
title: Ban git diff main in Test plan commands
status: committed
requester: Jayson De los Reyes
date: 2026-11-29
effort: low
impact: medium
review_by:
---

# Ban git diff main in Test plan commands

**Learning (word for word):**

- 2026-11-28 [review] Ban `git diff main` in Test plan commands with a lint rule or gate because a stale local `main` makes the check fail or pass for reasons outside the change; use `origin/main` or the merge base.

# Log

- 2026-11-29T09:16:33Z [capture] From the 2026-11-29 retro (L6), approved by Jayson De los Reyes. Status inbox, waiting for triage. Effort low, impact medium proposed by the AI.
2026-11-29T23:41:03Z [triage] Kept: a design-gate lint stops a stale local main deciding the check. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-11-30T13:13:01Z [commit] Committed by Jayson De los Reyes. Task docs/tasks/2026-11-30-ban-git-diff-main-in-test-plans/. Status committed.
