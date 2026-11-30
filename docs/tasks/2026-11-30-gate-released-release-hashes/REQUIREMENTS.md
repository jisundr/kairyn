---
task: 2026-11-30-gate-released-release-hashes
stage: requirements
summary: "A pytest fails when a released version's entry in plugin/release-hashes.json changes; new versions change freely."
---

# Requirements: Gate changes to a released entry of release-hashes.json

## Problem statement
`scripts/release_hashes.py --write` adds the hashes of every commit that has a version. After a rebase, commits that kept an old version add hashes to that old, released entry. Review 1 of a past task removed extra 0.21.3 hashes; a later regenerate put them back, and no review saw it. Upgrade trusts these entries to find unedited files, so a wrong released entry is a real bug. No check stops it today.

## Scope
In: a pytest that compares each released entry with the reference. (D1, D4)
In: CI history that lets this pytest run, not skip. (D4)
Out: changes to `scripts/release_hashes.py`, for example a regenerate that keeps released entries. The test only detects the change.
Out: a model instruction or a stage change. (D3)
Out: tags, releases or `/kairyn:release`.

## Requirements
- R1: When `uv run pytest` runs, the test suite shall compare each released version's entry in `plugin/release-hashes.json` with the same entry in that file at the merge base of `HEAD` and `origin/main` (the reference). (D1, D4)
- R2: If a released entry differs from its reference by any path or hash, the test shall fail. (D1)
- R3: When the test fails, it shall name each version and each path that differs. (A2)
- R4: The test shall not check the entry of a version that is not in the reference. (D2, D4)
- R5: If a released version's entry is missing from the current file, the test shall fail. (D1)
- R6: If the clone has no `origin/main` or no merge base with it (for example a shallow clone), the test shall skip with a reason that names the missing ref. (D4)
- R7: The CI `tests` job shall fetch the history and refs that the test needs, so the test runs in CI: `fetch-depth: 0`. (D4)

## Non-functional needs
- Accessibility: not applicable: no user interface.
- Performance: the test adds at most 2 s to `uv run pytest` on this repo. (A4)
- Security: not applicable: the test reads only git objects of this repo.
- Observability: the failure message names the versions and paths (R3).

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A2 | assumption | A failure that names the version and path is enough to fix it by hand. | owner |
| A4 | assumption | 2 s is a fair limit for one or two `git show` calls. | design |
| K1 | risk | Parallel PRs rebase and bump versions. A regenerate after a rebase can still write wrong released hashes; the test then fails and the author restores the entry by hand. | build |
| K2 | risk | In CI on a pull request, `origin/main` must exist after checkout with `fetch-depth: 0`. If it does not, the test skips and R7's criterion fails. | build |
| K3 | risk | A version that main already holds is released even if no one installed it. A branch that rebases onto a new main must restore that version's entry from main. | owner |

## Acceptance criteria
- [ ] A test with a temporary git repo shows: a hash added to a released entry fails the test. (R1, R2)
- [ ] The same test shows: a path removed from a released entry, or the whole entry removed, fails. (R2, R5)
- [ ] The failure message contains the version and the path. (R3)
- [ ] A change to an unreleased version's entry passes. (R4)
- [ ] With the release ref missing, the test skips and the reason names the ref. (R6)
- [ ] On this branch, `uv run pytest` passes and the gate test runs, not skips. (R1)
- [ ] The PR's CI `tests` jobs show the gate test ran (not skipped). (R7)
- [ ] `uv run pytest --durations` shows the gate test under 2 s. (A4)

## Open questions and answers
- Q1: What is a version's release reference? The grill said the `v<version>` tag, but no tags exist. Options: (A) the tag, skip versions with no tag; (B) released means merged to main: every entry in the file at the merge base with `origin/main` is released; (C) the tag when one exists, else main. Recommended: B. A: B, "Merged to main (recommended)" (Jayson De los Reyes, via the coordinator, 2026-11-30). See D4.

Approval: Jayson De los Reyes, 2026-11-30T13:18:54Z, "Approve as is" (via the coordinator)
