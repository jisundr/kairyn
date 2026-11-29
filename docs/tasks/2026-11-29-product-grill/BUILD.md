---
task: 2026-11-29-product-grill
stage: build
summary: "Red and green evidence for T1-T5, built by hand on PR #85 by the build stage steps, not by afk.py."
---

# Build

Built by hand on `feat/backlog-product-grill`, by the steps of `BUILD.md`. `afk.py` opens its own branch and pull request; the owner wanted PR #85. Done command: `uv run pytest` (and `claude plugin validate plugin` for T3, T4).

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | `b8471f1` | 1 (9 of 10 product tests fail) | `a9c771d` | 0 (927 passed) |
| T2 | `ad6e269` | 1 (8 new tests fail) | `8872a54` | 0 (935 passed) |
| T3 | `ab6c8b7` | 1 (5 skill tests fail) | `053884c` | 1: only `test_product_setup_skill_runs_ideas_then_capture`, a T4 test put in the T3 test commit |
| T4 | `abf211a` | 1 (that same test) | `3b665ac` | 0 (951 passed) |
| T5 | none: docs only | - | `22b82d6`, then `4f88ec8` | 1, then 0: `22b82d6` cut README words that `test_docs_name_the_backlog_stage` needs; `4f88ec8` put them back |

Flags: no feat or fix commit changes a test file. No escape hatch added.
