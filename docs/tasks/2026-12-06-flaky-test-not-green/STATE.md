---
task: 2026-12-06-flaky-test-not-green
title: "A test that passes only on re-run is flaky, not green"
stage: review
status: blocked   # in-progress | blocked | done
stages:
  grill: done
  requirements: done   # pending | in-progress | done
  design: done
  build: done
  gates: done
  review: done
created: 2026-12-06T23:47:15Z
updated: 2026-12-07T00:10:40Z
---

# Log

Newest entry last. One entry per stage run or notable event.

- 2026-12-06T23:47:15Z [requirements] Task created. Idea: docs/backlog/20261206082858-flaky-test-not-green.md.
- 2026-12-06T23:48:03Z [grill] Owner's grill answers recorded in CONCEPT.md (D1-D4). Approved by Jayson De los Reyes via the coordinator, 2026-12-07.
- 2026-12-06T23:48:03Z [requirements] REQUIREMENTS.md written (R1-R5). Waiting for the owner's approval.
- 2026-12-06T23:53:04Z [requirements] Approved by Jayson De los Reyes via the coordinator, as written; A1, A2, A3 and A5 confirmed.
- 2026-12-06T23:53:04Z [design] DESIGN.md written: option A, two fresh-checkout runs at the green check, tasks T1-T2. Waiting for the owner's approval.
- 2026-12-06T23:54:09Z [design] Approved by Jayson De los Reyes via the coordinator: option A; build, gates and review evals left not run. Build by hand on kairyn/2026-12-07-flaky-test-not-green.
- 2026-12-07T00:10:40Z [build] T1-T2 built by hand, test first. See BUILD.md.
- 2026-12-07T00:10:40Z [gates] testing 1159 passed, contract pass; evals gate lists build, check, gates, init, review, upgrade: not run, owner's choice. See GATES.md.
- 2026-12-07T00:10:40Z [review] REVIEW.md written: no finding needs a fix (F1 pre-existing, F2 nit). Merge decision pending.
- 2026-12-07T00:11:07Z [review] PR #104 opened: https://github.com/jisundr/kairyn/pull/104.
