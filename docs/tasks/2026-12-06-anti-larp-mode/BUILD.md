---
task: 2026-12-06-anti-larp-mode
stage: build
summary: "Red and green evidence for T1-T3 and the fix round, run by hand: uv run pytest tests/test_evidence.py at each commit."
---

# Build

Built by hand on `feat/anti-larp-evidence-check`, not by `afk.py`. Each exit is `uv run pytest -q tests/test_evidence.py` in a clean worktree at that commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | 57547ee | 1 (no `evidence.py`; no `Stop` entry) | c713165 | 0 |
| T2 | dafe331 | 1 (14 failed: outcomes, fixed, `cd` and `rtk`) | 5ac0d44 | 0 |
| T3 | 6addefc | 1 (5 failed: block cap, broken logs) | 48962c4 | 0 |
| T4 | none: no new test | - | ad6aa29 (chore) | `uv run pytest`: see GATES.md |

Before push, two test commits were amended: T1 renamed `exit_code` (`test_static.py` bans the word), T2 fixed its own assertion (the quoted sentence names `app.py`).

Real log: `read_log` on this build session's own transcript (2.9 MB) found 89 Bash runs with their exit and background flags.

Fix round: c420a96 (red, 1 failed) and e663285 (green, 50 passed): "fixed" inside a code span made no fixed claim; the `read_log` docstring names its three values.
