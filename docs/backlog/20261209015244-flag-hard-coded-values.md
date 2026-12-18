---
title: "Flag hard-coded hosts, URLs and keys in the build diff"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: low
impact: medium
review_by:
---

# Flag hard-coded hosts, URLs and keys in the build diff

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** The reviewer prompt and the commits gate do not flag new `localhost` or IP literals, URLs or key-like strings in non-test code. Proposal: add these patterns to the afk.py `flags()` list so they reach the BUILD.md flags and the reviewer, with pytest cases; a review eval only if the prompt changes. Overlap: flag-new-dependencies (parked); the two could become one red-flags idea. Source: `03 Playbooks/SDLC/05 Reviewing and Merging a PR.md`.

**KB sync 2026-12-19:** the reviewer reads the diff before the PR description; hard-coded URLs or keys and new dependencies are red flags.

# Log

2026-12-09T01:52:44Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-10T01:24:28Z [triage] Kept: Script check, no eval; may merge with flag-new-dependencies (parked). Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
