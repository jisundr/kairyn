---
task: 2026-12-06-anti-larp-mode
stage: build
summary: "Red and green evidence for T1-T3 and the fix round, run by hand: uv run pytest tests/test_evidence.py at each commit."
---

# Build

Built by hand on `feat/anti-larp-evidence-check`, not by `afk.py`. Commit ids are after the rebase onto `3683f16` (0.25.4); red and green ran before it. Each exit is `uv run pytest -q tests/test_evidence.py` in a clean worktree at that commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | e280445 | 1 (no `evidence.py`; no `Stop` entry) | a6f58ec | 0 |
| T2 | 3bb28ef | 1 (14 failed: outcomes, fixed, `cd` and `rtk`) | aaf22b9 | 0 |
| T3 | 67b9b74 | 1 (5 failed: block cap, broken logs) | e174975 | 0 |
| T4 | none: no new test | - | 9ac74d6 (chore) | `uv run pytest`: see GATES.md |

Before push, two test commits were amended: T1 renamed `exit_code` (`test_static.py` bans the word), T2 fixed its own assertion (the quoted sentence names `app.py`).

Real log: `read_log` on this build session's own transcript (2.9 MB) found 89 Bash runs with their exit and background flags.

Fix round: 0006e3c (red, 1 failed) and d78634b (green, 50 passed): "fixed" inside a code span made no fixed claim; the `read_log` docstring names its three values.

Design change round (option A): 8048d4d (red, 1 failed) and 897339f (green, 51 passed): the block reason asks for the whole final message again.
