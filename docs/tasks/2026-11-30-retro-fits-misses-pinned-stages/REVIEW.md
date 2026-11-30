---
task: 2026-11-30-retro-fits-misses-pinned-stages
stage: review
summary: "Each criterion has a passing test. Evals skipped by the coordinator: the new case fires only with .harness/pinned.txt, which no fixture has."
---

# Review: fits knows the pinned stage files

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 In this repo, fits prints `KAIRYN-OWNED` for `_slices.md` and `DESIGN.md` | `test_dev_harness.py::test_fits_says_kairyn_owned_for_each_pinned_file` passes |
| AC2 A temporary repo with a pinned file gets `KAIRYN-OWNED` | `test_retro.py::test_pinned_home_is_kairyn_owned` passes |
| AC3 The pinned names occur in one place | `.harness/pinned.txt` only; `grep -rn '"_slices.md"' tests plugin/scripts` finds no list (the hits read `plugin/stages/_slices.md` for its text) |
| AC4 Existing `test_retro.py` tests pass unchanged | `uv run pytest tests/test_retro.py`: 13 passed; no old test edited |
| AC5 `test_dev_harness.py` loops over the list and asserts it is not empty | `test_this_repo_takes_the_design_split_at_0_21_4_or_later` passes |
| AC6 `test_python39.py` passes | passes on python 3.9 (23 passed with `test_retro.py`) |

## Gates
- `testing`: `uv run pytest`, 1040 passed (after rebase onto 0.25.2). `contract`: `claude plugin validate plugin`, passed.
- `evals`: not run. `scripts/evals_gate.py` asks for retro, close, check, init (they depend on `plugin/scripts/retro.py`) and upgrade (`plugin/release-hashes.json`). Skipped by the coordinator's call, 2026-11-30: the new case fires only when `.harness/pinned.txt` exists, and no eval fixture or consumer repo has it, so the eval paths do not change. CI does not run this gate.
- accessibility, performance, observability, security: `not set`.

## Risky files
- `plugin/scripts/retro.py`: it ships. If `pinned_files` read a file consumers have, fits would send their learnings to the backlog by mistake.

## Findings
- None. Deviation: no `CHANGELOG.md` line in T3; `/kairyn:close` writes it after the merge, as for earlier tasks.

Decision: pending
