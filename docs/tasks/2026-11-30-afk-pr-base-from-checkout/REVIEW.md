---
task: 2026-11-30-afk-pr-base-from-checkout
stage: review
summary: "All 11 criteria have a passing pytest test; one finding fixed at review; evals skipped by the coordinator."
---

# Review: afk.py opens the pull request against the checkout's branch

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 Home checkout on `side`: `pr create --base main` | `test_afk_base.py::test_pr_base_is_the_default_branch_not_the_checkout_branch` (pass) |
| AC2 Home checkout behind `origin/main`: diff has only task commits | `test_afk_base.py::test_diff_base_is_origin_default_not_a_stale_checkout` (pass) |
| AC3 A new remote commit is fetched into the base | `test_afk_base.py::test_base_fetches_the_default_branch` (pass) |
| AC4 Remote default `trunk`: `pr create --base trunk` | `test_afk_base.py::test_default_branch_name_is_looked_up` (pass) |
| AC5 A failed lookup blocks with a line that names the repo | `test_afk_base.py::test_failed_lookup_blocks_and_names_the_repo` (pass) |
| AC6 Child bases from the child origin | `test_afk_repos.py::test_child_bases_come_from_the_child_origin`, `test_child_task_branch_starts_at_the_child_origin` (pass) |
| AC7 No-remote tests still pass | `test_afk.py::test_slice6_no_remote` (pass) |
| AC8 No base flag, no base key | `test_afk_base.py::test_no_base_override` (pass) |
| AC9 New task branch starts at `origin/main` | `test_afk_base.py::test_new_task_branch_starts_at_origin_default` (pass) |
| AC10 No remote: new task branch starts at HEAD | `test_afk_base.py::test_new_task_branch_without_origin_starts_at_head` (pass) |
| AC11 `uv run pytest` passes | 1014 passed |

## Gates
- evals: skipped by the coordinator (see `GATES.md`). `build`, `gates`, `review` have no pass at the current hash.
- accessibility, performance, observability, security: not set.

## Risky files
- `plugin/scripts/afk.py`: `origin_default` now runs `git ls-remote` and `git fetch` in each run with an origin. A remote that is slow or down blocks the run where it went on before (R5, by design).
- `plugin/scripts/afk.py` `ensure_worktree`: a new task branch takes the main checkout's task folder over origin's copy. If the checkout is on a branch with an older task folder, the older copy wins, as before this change.

## Findings
- F1: A plain `git fetch origin <name>` updates `origin/<name>` only under the default `remote.origin.fetch`. A narrow refspec left the diff base unset. Fixed in `a3f408e`: an explicit refspec, with a test.
- F2: `DESIGN.md` does not name `.kairyn/manifest.json`, `plugin/release-hashes.json` and `plugin/harness/.harness/workflows/afk-run.md`. T4 changed them for the version bump and the consumer doc. Fixed: named in T4, marked "Added at review".
- F3: The test remotes need `symbolic-ref HEAD refs/heads/main` (K2). A bare remote from `git init --bare` with no `init.defaultBranch` names `master`, which does not exist, so the lookup blocks. GitHub always names a HEAD.

Decision: pending
