---
task: 2026-12-06-clean-eval-env
stage: build
summary: "Red and green evidence for each T<n>, written by afk.py."
---

# Build

`afk.py` writes one row per `T<n>`: the test commit and its exit (not 0), the feat commit and its exit (0).

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | 5a904d5 | 1 | a32ba4d | 0 |
| T2 | 38e0b2a | 1 | 93cd2ac | 0 |
| T3 | 26260f6 | 1 | 2d6af5c | 0 |
| T4 | 6421d3b | 1 | b7b54d8 | 0 |
| T5 | 2440c93 | 1 | 3a16f13 | 0 |
| T6 | 643eb82 | 1 | 0c2b02b | 0 |

## Flags
- escape hatch: `.harness/workflows/afk-run.md:17` `# noqa` in feat(T5)
- escape hatch: `.harness/workflows/afk-run.md:17` `# noqa` in fix(T5)

## Review
- Review 1: AC11 (R1-R10) has no evidence. The diff has no re-baseline `summary.md`, so nothing shows a 10-run eval run whose summary names `claude-opus-5-5` and `medium`. DESIGN T6 says to run `/run-evals` on every eval except `product` and `design`, with a $105 cap. That run is still needed, or its results path must be cited in the task's own files (REVIEW.md or STATE.md).
- Review 2, after the fix round: Findings: none
