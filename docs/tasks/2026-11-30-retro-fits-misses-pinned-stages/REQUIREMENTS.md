---
task: 2026-11-30-retro-fits-misses-pinned-stages
stage: requirements
summary: "retro.py fits prints KAIRYN-OWNED for a pinned file; fits and test_dev_harness.py read the pinned files from one shared list."
---

# Requirements: fits knows the pinned stage files

## Problem statement

`retro.py fits .kairyn/stages/_slices.md` prints `FITS`. But `tests/test_dev_harness.py` requires this repo's `_slices.md` and `DESIGN.md` to match `plugin/stages/`. A retro moved a learning into `_slices.md` on `FITS`, and pytest failed. fits knows only plugin-owned homes (`retro.py:43`), not pinned files. (request)

## Scope
In: fits output for a pinned file; one shared list of pinned files that fits and the test read. (D1, D2)
Out: the `KAIRYN-OWNED` rule in `RETRO.md`, which already sends the learning to the backlog; the `owner_of` rules in `kairyn_files.py`; upgrade behavior; new pinned files. (A2)

## Requirements
- R1: When the home is a pinned file, fits shall print `KAIRYN-OWNED`. (D2)
- R2: fits and `tests/test_dev_harness.py` shall read the pinned files from one shared list. (D1)
- R3: If a repo has no pinned files, fits shall print what it prints today for each home. (A1)
- R4: The test in `tests/test_dev_harness.py` shall check each file in the shared list, and it shall fail if the list is empty. (D1)

## Non-functional needs
- Compatibility: `retro.py` stays standard library only and runs on python3 3.9. (A3)
- Others: not applicable: no source states a need.

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | A consumer repo pins no files. Only this repo pins `DESIGN.md` and `_slices.md`. | design |
| A2 | assumption | `RETRO.md` needs no change: it already treats `KAIRYN-OWNED` as "backlog, with that word". | design |
| A3 | assumption | `retro.py` keeps the rule in its docstring: standard library only, python3 3.9. | design |
| K1 | risk | The list lives where `retro.py` in a consumer repo cannot find it, or finds a wrong one. | design |

## Acceptance criteria
- [ ] In this repo, `retro.py fits .kairyn/stages/_slices.md --add "x"` prints `KAIRYN-OWNED`. Same for `DESIGN.md`. (R1)
- [ ] A pytest makes a temporary repo with a pinned file and gets `KAIRYN-OWNED` from fits. (R1)
- [ ] The pinned file names occur in one place only; `grep` finds no second copy in `tests/` or `plugin/scripts/`. (R2)
- [ ] The existing `tests/test_retro.py` tests pass unchanged, with no pinned list in their temporary repos. (R3)
- [ ] `test_dev_harness.py` loops over the shared list and asserts it is not empty. (R4)
- [ ] `tests/test_python39.py` passes. (NFR)

## Open questions and answers
- None.

Approval: Jayson De los Reyes, 2026-11-30T13:15:13Z, "Approve" (via the coordinator)
