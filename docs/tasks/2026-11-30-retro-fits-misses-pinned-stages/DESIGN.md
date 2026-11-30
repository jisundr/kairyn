---
task: 2026-11-30-retro-fits-misses-pinned-stages
stage: design
summary: "This repo lists its pinned files in .harness/pinned.txt. retro.py fits reads it from --root; test_dev_harness.py reads it through retro.py."
---

# Design: fits knows the pinned stage files

## Approach
Option A. The list lives in this repo, in `.harness/pinned.txt` (new): one repo path per line, `#` for comments. `plugin/harness/` does not ship it, so init never installs it. A consumer repo has no list, and fits prints what it prints today (R3, K1). `retro.py` gets `pinned_files(root)`. `fits` prints `KAIRYN-OWNED` when the home is in that list (R1). `tests/test_dev_harness.py` imports `pinned_files` and checks each file against `plugin/stages/` (R2, R4). Thus the names occur only in `.harness/pinned.txt`, and one parser reads them. `RETRO.md` does not change (A2).

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | `.harness/pinned.txt` in this repo, read from `--root` by `retro.py`; the test calls `retro.pinned_files` | 1 new file, ~10 lines in `retro.py`, test edits | Low. A non-`.md` file under `.harness/` needs no budget (`budgets.py` checks only `*.md`). |
| B | A `PINNED` constant in `plugin/scripts/kairyn_files.py`, imported by fits and the test | Smaller | High: it ships. In a consumer repo, `.kairyn/stages/DESIGN.md` is the user's file, and fits says `KAIRYN-OWNED` by mistake (breaks R3, K1). |
| C | A `pinned:` key in `.harness/budgets.yml` | Parser change in `budgets.py` | Medium: mixes size budgets with pins; `budgets.yml` is a shipped, repo-owned file, so consumers get the key and upgrades merge it. |

## Tasks
- T1: Tracer bullet. fits reads `.harness/pinned.txt` and prints `KAIRYN-OWNED` for a listed home; `pinned_files(root)` returns `[]` with no file and skips blank and `#` lines. Docstring names the new case. Files: `tests/test_retro.py`, `plugin/scripts/retro.py`. Done: `uv run pytest tests/test_retro.py tests/test_python39.py` exits 0.
- T2: This repo pins its files through the list. Add `.harness/pinned.txt` with `.kairyn/stages/DESIGN.md` and `.kairyn/stages/_slices.md`. `test_dev_harness.py` loops over `pinned_files(ROOT)`, asserts the list is not empty, and asserts fits prints `KAIRYN-OWNED` for each. Files: `.harness/pinned.txt` (new), `tests/test_dev_harness.py`. after: T1. Done: `uv run pytest tests/test_dev_harness.py` exits 0.
- T3: Release. Bump the patch version in `plugin/.claude-plugin/plugin.json`, run `uv run python scripts/release_hashes.py --write` and `python3 plugin/scripts/upgrade.py --root .`, add a CHANGELOG Unreleased line. Files: `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `CHANGELOG.md`. after: T2. Done: `uv run pytest && claude plugin validate plugin` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 In this repo, fits prints `KAIRYN-OWNED` for `_slices.md` and `DESIGN.md` | T2 | `test_dev_harness.py`: runs fits on each pinned file of this repo |
| AC2 A temporary repo with a pinned file gets `KAIRYN-OWNED` | T1 | `test_retro.py::test_pinned_home_is_kairyn_owned` (also a `#` comment and a blank line) |
| AC3 The pinned names occur in one place | T2 | `test_dev_harness.py`: no literal `_slices.md` list; `grep -rn '"_slices.md"' tests plugin/scripts` finds nothing |
| AC4 Existing `test_retro.py` tests pass unchanged | T1 | `uv run pytest tests/test_retro.py` |
| AC5 `test_dev_harness.py` loops over the list and asserts it is not empty | T2 | `test_dev_harness.py` |
| AC6 `test_python39.py` passes | T1 | `uv run pytest tests/test_python39.py` |

Approval: Jayson De los Reyes, 2026-11-30T13:17:05Z, "Approve" (via the coordinator)
