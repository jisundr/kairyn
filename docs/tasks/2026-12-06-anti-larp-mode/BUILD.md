---
task: 2026-12-06-anti-larp-mode
stage: build
summary: "Red and green evidence for T1-T3 and the fix round, run by hand: uv run pytest tests/test_evidence.py at each commit."
---

# Build

Built by hand on `feat/anti-larp-evidence-check`, not by `afk.py`. Commit ids are after the rebase onto `74607af`; red and green ran before it. Each exit is `uv run pytest -q tests/test_evidence.py` in a clean worktree at that commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | ee1449a | 1 (no `evidence.py`; no `Stop` entry) | db9cd3e | 0 |
| T2 | 77e0aea | 1 (14 failed: outcomes, fixed, `cd` and `rtk`) | 217bc2c | 0 |
| T3 | aa2e2d2 | 1 (5 failed: block cap, broken logs) | de54e95 | 0 |
| T4 | none: no new test | - | 85990a1 (chore) | `uv run pytest`: see GATES.md |

Before push, two test commits were amended: T1 renamed `exit_code` (`test_static.py` bans the word), T2 fixed its own assertion (the quoted sentence names `app.py`).

Real log: `read_log` on this build session's own transcript (2.9 MB) found 89 Bash runs with their exit and background flags.

Fix round: b5bd3ac (red, 1 failed) and a408182 (green, 50 passed): "fixed" inside a code span made no fixed claim; the `read_log` docstring names its three values.
