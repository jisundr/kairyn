---
task: 2026-11-30-retro-fits-misses-pinned-stages
stage: build
summary: "Built by hand, test-first, in place of afk.py (cost cap $5): red and green exits per T<n>."
---

# Build

Built by hand in place of `afk.py`, to stay under the $5 cap (coordinator). Same rule: the done command fails at the test commit and passes at the feat commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | 22a206c | 1 (2 failed) | 6f66725 | 0 (23 passed) |
| T2 | 3e581b9 | 1 (2 failed) | 6e24b28 | 0 |
| T3 | none: release step, no test | n/a | efd475f | 0 (`uv run pytest`: 1040 passed after rebase onto 0.25.2; `claude plugin validate plugin`: passed) |
