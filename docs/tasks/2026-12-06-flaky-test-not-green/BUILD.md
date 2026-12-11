---
task: 2026-12-06-flaky-test-not-green
stage: build
summary: "Red and green evidence for T1 and T2, run by hand: uv run pytest tests/test_afk.py at each commit in a clean worktree."
---

# Build

Built by hand on `kairyn/2026-12-07-flaky-test-not-green`, not by `afk.py`. Each exit is `uv run pytest -q tests/test_afk.py` in a clean detached worktree at that commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | ea2bb61 | 1 (4 failed: three flaky cases, two green runs) | 2474462 | 0 (78 passed) |
| T2 | none: no new test | - | 1d704f0 (chore) | `uv run pytest`: see GATES.md |

Before push, the test commit was amended two times: its docstring said "exits with each" and then "exits ... in order", and `test_static.py` bans that word outside exit codes. The plain-failure test (R3) passed at the red commit too: today's code already blocks with "green check exited 1".
