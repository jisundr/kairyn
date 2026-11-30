---
task: 2026-11-30-afk-pr-base-from-checkout
stage: design
summary: "One Run.origin_default(root) lookup: ls-remote --symref, one fetch per repo, used by the PR base, the diff base and new task branches."
---

# Design: afk.py opens the pull request against the checkout's branch

## Approach
Option A. One method `Run.origin_default(root)` answers every base question for a repo. It meets R1 to R10 with plain git and no new dependency.

- `origin_default(root)` returns `None` when `root` has no origin remote (R7, R10). Else it runs `git ls-remote --symref origin HEAD` and reads the name from the `ref: refs/heads/<name>\tHEAD` line (R4). Then it runs `git fetch -q origin <name>`, which updates `origin/<name>` (R3). It returns `<name>`.
- It caches the name per repo root, so a run fetches once per repo (A4).
- A failed `ls-remote`, no `ref:` line or a failed fetch raises `Blocked("<root>: cannot read the default branch of origin: <git error>")` (R5). The existing `except Blocked` paths log it to `STATE.md`, or print it when no `STATE.md` exists yet.
- `base()`: `merge-base HEAD origin/<name>` when `origin_default(self.code_root)` gives a name, else the merge base with the home checkout HEAD as today (R2, R7).
- `publish()`: `gh pr create --base <name>` from `origin_default(root)`. No `symbolic-ref` of the checkout (R1).
- `add_worktree(root, wt, branch, start)`: a new branch starts at `start`. `ensure_worktree` and `resolve_repo` pass `origin/<name>`, or `HEAD` with no origin (R9, R10). An existing branch or worktree keeps its start point (K1).
- R6: `resolve_repo` and `publish` call the same method with the child root.
- R8: no new flag and no afk.yml key.
- `.harness/workflows/afk-run.md` gets one line on the bases (A5). `plugin.json` goes to 0.24.1, for the `version-bump` check.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | `git ls-remote --symref origin HEAD`, then `git fetch origin <name>`. | About 30 lines in `afk.py`. No new tool. | A remote with an unborn HEAD gives no name, and the run blocks. GitHub always has a HEAD. The test remotes need `symbolic-ref HEAD refs/heads/main` (K2). |
| B | `gh repo view --json defaultBranchRef`, then `git fetch`. | About the same code, plus a `gh` stub change. | Needs `gh` and network auth for the diff base. A run with no `gh` (it pushes but opens no pull request today) loses its diff base. |
| C | `git remote set-head origin --auto`, then `symbolic-ref refs/remotes/origin/HEAD`. | About the same code. | Writes `refs/remotes/origin/HEAD` in the person's repo on each run: a side effect outside the task. |

## Tasks
- T1: Tracer bullet: `origin_default` and the pull request base. Add the method and use it in `publish`. Add `symbolic-ref HEAD refs/heads/main` to `with_remote` and `child_remote`. Tests: home checkout on `side` gives `--base main`; a remote default `trunk` gives `--base trunk`. Files: `plugin/scripts/afk.py`, `tests/test_afk.py`, `tests/test_afk_repos.py`, `tests/test_afk_base.py` (new). after: none. Done: `uv run pytest tests/test_afk_base.py tests/test_afk.py tests/test_afk_repos.py` exits 0.
- T2: The diff base and the fetch. `base()` uses `origin/<name>`. Tests: a home checkout behind `origin/main` gives a reviewer diff with only the task's commits; a commit pushed to the remote after the last fetch is in the base; a deleted remote blocks with a `STATE.md` line that names the repo. Files: `plugin/scripts/afk.py`, `tests/test_afk_base.py`. after: T1. Done: `uv run pytest tests/test_afk_base.py` exits 0.
- T3: New task branches. `add_worktree` takes a start point; `ensure_worktree` and `resolve_repo` pass `origin/<name>` or `HEAD`. Tests: home checkout on `side` gives a task branch with no `side` commit; the child repo too; no remote starts at the home checkout HEAD. Files: `plugin/scripts/afk.py`, `tests/test_afk_base.py`, `tests/test_afk_repos.py`. after: T2. Done: `uv run pytest tests/test_afk_base.py tests/test_afk_repos.py` exits 0.
- T4: Docs and version. One line in `afk-run.md`, `harness_docs.py --write`, `plugin.json` 0.24.1, budgets. Files: `.harness/workflows/afk-run.md`, `plugin/.claude-plugin/plugin.json`. Added at review: `plugin/harness/.harness/workflows/afk-run.md`, `plugin/release-hashes.json`, `.kairyn/manifest.json`. after: T3. Done: `uv run pytest` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 home checkout on `side`, `pr create --base main` | T1 | `test_afk_base.py::test_pr_base_is_the_default_branch_not_the_checkout_branch` |
| AC2 home checkout behind `origin/main`, diff has only task commits | T2 | `test_afk_base.py::test_diff_base_is_origin_default_not_a_stale_checkout` |
| AC3 a new remote commit is fetched into the base | T2 | `test_afk_base.py::test_base_fetches_the_default_branch` |
| AC4 remote default `trunk`, `pr create --base trunk` | T1 | `test_afk_base.py::test_default_branch_name_is_looked_up` |
| AC5 a failed fetch blocks with a line that names the repo | T2 | `test_afk_base.py::test_failed_lookup_blocks_and_names_the_repo` |
| AC6 child pull request base from the child remote, child checkout on another branch | T1, T3 | `test_afk_repos.py::test_child_bases_come_from_the_child_origin` |
| AC7 no-remote tests still pass | T2 | `test_afk.py::test_slice6_no_remote` |
| AC8 no base flag and no base key | T4 | `test_afk_base.py::test_no_base_override` (reads `--help` and `plugin/templates/afk.yml`) |
| AC9 home checkout on `side`, new task branch starts at `origin/main` | T3 | `test_afk_base.py::test_new_task_branch_starts_at_origin_default` |
| AC10 no remote, new task branch starts at the home checkout HEAD | T3 | `test_afk_base.py::test_new_task_branch_without_origin_starts_at_head` |
| AC11 `uv run pytest` passes | T4 | `uv run pytest` |

Approval: Jayson De los Reyes, 2026-11-30T13:16:51Z, "Approve" (via the coordinator)
