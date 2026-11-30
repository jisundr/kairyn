---
title: afk.py opens the pull request against the checkout's branch
status: committed
requester: Jayson De los Reyes
date: 2026-11-29
effort: low
impact: medium
review_by:
---

# afk.py opens the pull request against the checkout's branch

**Learning (word for word):**

- 2026-11-28 [close] `afk.py` opens the pull request against the branch of the checkout it runs from. Run it from a checkout on `main`, or open the pull request with `gh pr create --base main`.

Merged from afk-home-checkout-on-main (owner, triage 2026-11-29):

- 2026-11-28 [close] afk.py diffs the task branch from its merge base with the home checkout's HEAD. Keep the home checkout on the current main, or the review reads merged work as the task's.

# Log

- 2026-11-29T09:16:33Z [capture] From the 2026-11-29 retro (L8), approved by Jayson De los Reyes. Status inbox, waiting for triage. Effort low, impact medium proposed by the AI.
2026-11-29T23:41:03Z [triage] Kept: afk.py takes the PR base and the review diff base from the home checkout (afk.py:950, :599); merged with afk-home-checkout-on-main: use the default branch for both. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-11-30T13:12:59Z [commit] Committed by Jayson De los Reyes. Task docs/tasks/2026-11-30-afk-pr-base-from-checkout/. Status committed.
