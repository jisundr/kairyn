---
task: 2026-11-30-gate-released-release-hashes
title: "Gate changes to a released entry of release-hashes.json"
stage: review
status: blocked   # in-progress | blocked | done
stages:
  grill: done
  requirements: done   # pending | in-progress | done
  design: done
  build: done
  gates: done
  review: done
created: 2026-11-30T13:12:59Z
updated: 2026-11-30T13:35:47Z
---

# Log

Newest entry last. One entry per stage run or notable event.

- 2026-11-30T13:12:59Z [requirements] Task created. Idea: docs/backlog/20261129091633-gate-released-release-hashes.md.
- 2026-11-30T13:13:54Z [grill] Owner's grill answers recorded in CONCEPT.md (D1-D3). Approved by Jayson De los Reyes via the coordinator.
- 2026-11-30T13:13:54Z [requirements] REQUIREMENTS.md written. Q1 open: no release tags exist, so the owner picks the rule for "released". Blocked on Q1 and approval.
- 2026-11-30T13:16:39Z [grill] Owner changed D1 (D4): released means merged to main; the reference is the file at the merge base with origin/main. "Merged to main (recommended)".
- 2026-11-30T13:16:39Z [requirements] Q1 answered by D4. Waiting for approval.
- 2026-11-30T13:18:54Z [requirements] Approved by Jayson De los Reyes via the coordinator: "Approve as is". K1 stays out of scope.
- 2026-11-30T13:18:54Z [design] DESIGN.md written: option A (functions in scripts/release_hashes.py, a gate test, fetch-depth 0 in CI). Waiting for approval.
- 2026-11-30T13:19:54Z [design] Approved by Jayson De los Reyes via the coordinator: "Approve". Next stage build.
- 2026-11-30T13:24:49Z [build] T1 and T2 built test-first by hand (red 2 and 1, green 0). Fix round 681f2fb.
- 2026-11-30T13:24:49Z [gates] testing and contract pass; design passes after F1 (DESIGN.md T2 names tests/test_github_files.py).
- 2026-11-30T13:24:49Z [review] REVIEW.md: all criteria have evidence; AC7 waits for the pull request's CI. Decision pending: the owner approves the PR.
- 2026-11-30T13:35:47Z [review] PR #91 opened; all CI checks pass and the gate test runs in both tests jobs (AC7). Waiting for the owner to approve the PR.
