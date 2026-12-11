---
task: 2026-12-06-anti-larp-mode
stage: build
summary: "Red and green evidence for T1-T3 and the fix round, run by hand: uv run pytest tests/test_evidence.py at each commit."
---

# Build

Built by hand on `feat/anti-larp-evidence-check`, not by `afk.py`. Commit ids are after the rebase onto `2eb8890` (0.25.4); red and green ran before it. Each exit is `uv run pytest -q tests/test_evidence.py` in a clean worktree at that commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | 80e8fa0 | 1 (no `evidence.py`; no `Stop` entry) | b037509 | 0 |
| T2 | b1535a4 | 1 (14 failed: outcomes, fixed, `cd` and `rtk`) | dadecda | 0 |
| T3 | e20027e | 1 (5 failed: block cap, broken logs) | 15e0e11 | 0 |
| T4 | none: no new test | - | c1d6ce6 (chore) | `uv run pytest`: see GATES.md |

Before push, two test commits were amended: T1 renamed `exit_code` (`test_static.py` bans the word), T2 fixed its own assertion (the quoted sentence names `app.py`).

Real log: `read_log` on this build session's own transcript (2.9 MB) found 89 Bash runs with their exit and background flags.

Fix round: 787b2f7 (red, 1 failed) and 323c61c (green, 50 passed): "fixed" inside a code span made no fixed claim; the `read_log` docstring names its three values.

Design change round (option A): f9b6ba3 (red, 1 failed) and df99aaa (green, 51 passed): the block reason asks for the whole final message again.
