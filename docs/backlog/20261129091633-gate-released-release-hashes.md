---
title: Gate changes to a released entry of release-hashes.json
status: committed
requester: Jayson De los Reyes
date: 2026-11-29
effort: low
impact: medium
review_by:
---

# Gate changes to a released entry of release-hashes.json

**Learning (word for word):**

- 2026-11-28 [review] Ban changes to a released entry of `plugin/release-hashes.json` with a contract gate check, because a regenerate after a rebase put back extra 0.21.3 hashes that review 1 removed, and no review saw it.

# Log

- 2026-11-29T09:16:33Z [capture] From the 2026-11-29 retro (L12), approved by Jayson De los Reyes. Status inbox, waiting for triage. Effort low, impact medium proposed by the AI.
2026-11-29T23:41:03Z [triage] Kept: a test against the release tag catches a regenerated released entry. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-11-30T13:12:59Z [commit] Committed by Jayson De los Reyes. Task docs/tasks/2026-11-30-gate-released-release-hashes/. Status committed.
