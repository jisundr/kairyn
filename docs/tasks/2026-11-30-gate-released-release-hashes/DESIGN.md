---
task: 2026-11-30-gate-released-release-hashes
stage: design
summary: "release_hashes.py gets released_changes(); a test compares the file at the merge base with origin/main; CI tests get fetch-depth 0."
---

# Design: Gate changes to a released entry of release-hashes.json

## Approach
Option A. `scripts/release_hashes.py` gets two functions. `released_changes(base, current)` compares two parsed files and returns one line per difference: `<version>: <path> <what>` (R2, R3, R5). It reads only the versions in `base`, so a version new on the branch is never checked (R4). `base_hashes(root, ref="origin/main")` runs `git merge-base HEAD <ref>`, then `git show <base>:plugin/release-hashes.json`, and returns the parsed file. It returns `None` when the ref or the merge base is missing, or when the file is not at the merge base (R6). `tests/test_release_hashes.py` gets the gate test: it calls both on this repo and skips when `base_hashes` returns `None`, with the ref in the reason (R1, R6). The CI `tests` job gets `fetch-depth: 0`, so `origin/main` and the full history exist there (R7). On a pull request, HEAD is GitHub's merge commit, so the merge base is the tip of `main`. Nothing under `plugin/` changes, so no version bump is needed.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | Two functions in `scripts/release_hashes.py`, one gate test and unit tests in `tests/test_release_hashes.py`, `fetch-depth: 0` in the CI `tests` job | ~30 lines of code, ~60 lines of tests, 2 lines of CI | Low. Full history makes the CI checkout a few seconds slower. |
| B | A separate `scripts/check_released_hashes.py` run as its own CI job, like `version-bump` | New script and job; the job must become a required check in `scripts/github_settings.py` | Medium: it does not run in `uv run pytest` locally, which D3 asks for. |
| C | Compare each released entry with the file at every merged commit that first added that version | More git calls (one per version) | Medium: slower, and it rejects entries that main already changed on purpose before this gate. |

## Tasks
- T1: Tracer bullet. `released_changes` and `base_hashes` in `scripts/release_hashes.py`; unit tests with a temporary git repo that has a `main` branch and a feature branch; the gate test on this repo. Files: `scripts/release_hashes.py`, `tests/test_release_hashes.py`. Done: `uv run pytest tests/test_release_hashes.py` exits 0.
- T2: CI and docs. Add `fetch-depth: 0` to the `tests` job in `.github/workflows/ci.yml`. Say in `.harness/workflows/pull-request.md` that a test fails when a released entry changes, and that you restore the entry from `origin/main`. Run `uv run python plugin/scripts/harness_docs.py --write`. Files: `.github/workflows/ci.yml`, `.harness/workflows/pull-request.md`, `tests/test_github_files.py` (a test that the `tests` job has `fetch-depth: 0`). after: T1. Done: `uv run pytest && python3 plugin/scripts/budgets.py --root .` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 A hash added to a released entry fails | T1 | `test_release_hashes.py::test_released_changes_finds_an_added_hash` (pure) and `::test_base_hashes_reads_the_merge_base` (temporary repo) |
| AC2 A path removed, or the whole entry removed, fails | T1 | `::test_released_changes_finds_a_removed_path_and_a_removed_version` |
| AC3 The failure message has the version and the path | T1 | Same tests assert the line `0.1.0: .kairyn/stages/X.md ...` |
| AC4 A change to an unreleased version passes | T1 | `::test_released_changes_ignores_a_new_version` |
| AC5 A missing ref skips, and the reason names it | T1 | `::test_base_hashes_is_none_without_the_ref` (temporary repo with no `origin/main`); the gate test's skip reason has the ref |
| AC6 On this branch the gate test runs and passes | T1 | `uv run pytest tests/test_release_hashes.py -rs` shows no skip for `test_no_released_entry_changed` |
| AC7 In CI the gate test runs, not skips | T2 | Manual: the PR's `tests` job logs show 0 skipped (today the two shallow-clone skips also go away) |
| AC8 The gate test takes less than 2 s | T1 | `uv run pytest tests/test_release_hashes.py --durations=5` |

Approval: Jayson De los Reyes, 2026-11-30T13:19:54Z, "Approve" (via the coordinator)
