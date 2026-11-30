---
task: 2026-11-30-ban-git-diff-main-in-test-plans
title: "Ban git diff main in Test plan commands"
stage: review
status: blocked   # in-progress | blocked | done
stages:
  grill: done
  requirements: done   # pending | in-progress | done
  design: done
  build: done
  gates: done
  review: in-progress
created: 2026-11-30T13:13:01Z
updated: 2026-11-30T13:27:56Z
---

# Log

Newest entry last. One entry per stage run or notable event.

- 2026-11-30T13:13:01Z [requirements] Task created. Idea: docs/backlog/20261129091633-ban-git-diff-main-in-test-plans.md.
- 2026-11-30T13:13:40Z [grill] The owner grilled the idea before the task: D1-D4 in CONCEPT.md. Concept approved by Jayson De los Reyes via the coordinator.
- 2026-11-30T13:14:15Z [requirements] REQUIREMENTS.md written: R1-R7, A1 places the check at /kairyn:build readiness and the design gate. Waiting for the owner's approval.
- 2026-11-30T13:18:34Z [requirements] Approved by Jayson De los Reyes via the coordinator: "Approve", A1 included.
- 2026-11-30T13:18:59Z [design] DESIGN.md written: option A, a regex lint in afk.py run by readiness and the design gate; T1, T2. Waiting for the owner's approval.
- 2026-11-30T13:19:58Z [design] Approved by Jayson De los Reyes via the coordinator: "Approve". Next: build, by hand on feat/ban-git-diff-main.
- 2026-11-30T13:27:56Z [build] T1, T2 built by hand test-first; one review fix round (F1). Version 0.25.0. pytest passes.
- 2026-11-30T13:27:56Z [gates] Evals skipped by the owner's choice ("Skip evals, pytest only"). pytest and plugin validate pass.
- 2026-11-30T13:27:56Z [review] REVIEW.md written. Waiting for the owner's merge decision on the pull request.
