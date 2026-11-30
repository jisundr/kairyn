---
task: 2026-11-30-afk-pr-base-from-checkout
stage: build
summary: "Red and green evidence for T1-T4 and one fix, built by hand by the build stage steps, not by afk.py."
---

# Build

Built by hand on `feat/afk-pr-base-default-branch`, by the steps of `BUILD.md`. Done commands as in `DESIGN.md`. Commits after the rebase onto `origin/main` (0.25.0).

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | `0e0fb16` | 1 (3 of 103 fail: PR base `side`, `main`, child `other`) | `d7a6535` | 0 (103 passed) |
| T2 | `1311e46` | 1 (3 of 6 fail: diff holds `merged.py`, `late.py`; no block) | `b82c13c` | 0 (162 passed) |
| T3 | `2e18762` | 1 (2 fail: the `side` and child `other` commits are in the task branch) | `50ecc68` | 1: only the `budgets.py` check, `REQUIREMENTS.md` 1568/1500 tokens; `601c4f0` cut it |
| T4 | none: docs, version | - | `601c4f0` | 0 (full suite) |
| Fix F1 | in `a3f408e` | 1 without the fix (checked by hand) | `a3f408e` | 0 |

Flags: no feat commit changes a test file. `a3f408e` adds one test and changes no old one. No escape hatch added.
