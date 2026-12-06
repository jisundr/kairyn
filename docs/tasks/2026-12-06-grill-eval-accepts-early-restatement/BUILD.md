---
task: 2026-12-06-grill-eval-accepts-early-restatement
stage: build
summary: "Red and green evidence for each T<n>, written by afk.py."
---

# Build

`afk.py` writes one row per `T<n>`: the test commit and its exit (not 0), the feat commit and its exit (0).

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | eac4ba5 | 1 | 5fca97e | 0 |
| T2 | c64900a | 1 | 20d8433 | 0 |
| T3 | 71f32b9 | 1 | 4170246 | 0 |
| T4 | b859be0 | 1 | 3c66ace | 0 |

## Flags
- test edit: `tests/test_grill_checks.py` in fix

## Review
- Review 1: Findings: none
