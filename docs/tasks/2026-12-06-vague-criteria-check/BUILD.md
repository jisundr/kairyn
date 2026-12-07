---
task: 2026-12-06-vague-criteria-check
stage: build
summary: "Red and green evidence for T1-T4, built by hand in the worker session, not by afk.py."
---

# Build

Built by hand, tests first. T1-T3 share one test commit and one feat commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1-T3 | 5a0a773 | 1 (41 failed) | 359a327 | 0 |
| T4 | - | - | ec6ca77 | 0 (`uv run pytest`: 1207 passed) |
| T5 | - | - | eval run 20261207T002526Z | PASS, $25.50 |

## Flags
- None

## Review
- Review 1: Findings: F1, F2 in REVIEW.md, both accepted limits.
