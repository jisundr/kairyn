---
task: 2026-11-30-retro-fits-misses-pinned-stages
stage: build
summary: "Built by hand, test-first, in place of afk.py (cost cap $5): red and green exits per T<n>."
---

# Build

Built by hand in place of `afk.py`, to stay under the $5 cap (coordinator). Same rule: the done command fails at the test commit and passes at the feat commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | d6ea89a | 1 (2 failed) | 819f354 | 0 (23 passed) |
| T2 | 2c1f217 | 1 (2 failed) | 0e709eb | 0 |
| T3 | none: release step, no test | n/a | 3518a80 | 0 (`uv run pytest`: 995 passed; `claude plugin validate plugin`: passed) |
