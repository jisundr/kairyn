---
task: 2026-11-30-retro-fits-misses-pinned-stages
stage: build
summary: "Built by hand, test-first, in place of afk.py (cost cap $5): red and green exits per T<n>."
---

# Build

Built by hand in place of `afk.py`, to stay under the $5 cap (coordinator). Same rule: the done command fails at the test commit and passes at the feat commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | 66c99f0 | 1 (2 failed) | 012d261 | 0 (23 passed) |
| T2 | c1a1e70 | 1 (2 failed) | d634017 | 0 |
| T3 | none: release step, no test | n/a | 80596a7 | 0 (`uv run pytest`: 1006 passed after rebase onto 0.25.0; `claude plugin validate plugin`: passed) |
