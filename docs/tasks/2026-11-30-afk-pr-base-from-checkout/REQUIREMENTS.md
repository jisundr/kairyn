---
task: 2026-11-30-afk-pr-base-from-checkout
stage: requirements
summary: "afk.py opens the pull request against origin's default branch and diffs from it, fetched fresh, whatever branch the home checkout is on."
---

# Requirements: afk.py opens the pull request against the checkout's branch

## Problem statement
afk.py takes two bases from the home checkout. `publish` opens the pull request against the branch of the home checkout (afk.py:950). `Run.base()` diffs the task branch from its merge base with the home checkout HEAD (afk.py:599). If the home checkout is on another branch, the pull request targets that branch. If the home checkout is behind main, the review reads merged work as the task's work. Today a person must keep the home checkout on the current main, or fix the pull request by hand.

## Scope
In: the pull request base from origin's default branch. (D1)
In: the diff base from `origin/<default>`, fetched fresh. (D2, D3)
In: a new task branch starts at `origin/<default>`, fetched fresh. (D7)
In: the same rule for a child repo, with the child's origin. (A2)
In: the `.harness/workflows/afk-run.md` text that names the bases. (A5)
Out: a flag or afk.yml key that overrides the base. (D6)
Out: the merge in `/kairyn:review approve`. It merges the pull request that `gh` already has.

## Requirements
- R1: When afk.py opens a pull request in a repo with an origin remote, afk.py shall pass origin's default branch as `--base`. (D1, D5)
- R2: While a repo has an origin remote, afk.py shall use the merge base of the task branch HEAD and `origin/<default>` as the diff base. (D2, D5)
- R3: When a run first needs a base in a repo, afk.py shall fetch the default branch from origin. (D3, A4)
- R4: The afk.py base lookup shall read the default branch name from origin, not from a fixed name. (D4)
- R5: If afk.py cannot read or fetch origin's default branch, afk.py shall block the run with one line that names the repo and the failure. (A3)
- R6: Where `STATE.md` names a child repo, afk.py shall apply R1 to R5 to the child repo with the child's origin. (A2)
- R7: If a repo has no origin remote, afk.py shall use the merge base with the home checkout HEAD as the diff base, as today. (A1)
- R8: The afk.py base lookup shall read no flag and no afk.yml key. (D6)
- R9: When afk.py makes a new task branch in a repo with an origin remote, afk.py shall start it at `origin/<default>`, with the lookup and fetch of R3 to R5. (D7)
- R10: If a repo has no origin remote, afk.py shall start a new task branch at the home checkout HEAD, as today. (A1)

## Non-functional needs
State only what a source states. Else: not applicable: <reason>.
- Accessibility: not applicable: no user interface changes.
- Performance: one fetch per repo per run, not one per diff. (A4)
- Security: not applicable: the change reads only the repo's own origin.
- Observability: a block names the repo and the failure. (R5)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | With no origin remote, there is no default branch to read. The diff base stays as today; there is no push and no pull request (D11 of the AFK run). | Jayson De los Reyes |
| A2 | assumption | A child repo gets the same rule as the home repo: its pull request and diff base come from the child's origin. | Jayson De los Reyes |
| A3 | assumption | When origin exists but the lookup or fetch fails, the run blocks. It does not fall back to the home checkout, because that is the bug. | Jayson De los Reyes |
| A4 | assumption | afk.py fetches once per repo per run and reuses the result for every diff in that run. | design |
| A5 | assumption | The repo rule "change a workflow, update its `.harness` doc" applies: `afk-run.md` states the new bases. | design |
| K1 | risk | An existing task branch keeps its start point. A branch made before this change from another branch keeps those commits. | Jayson De los Reyes |
| K2 | risk | A local bare test remote has no `origin/HEAD` and can name an unborn branch. The lookup must work against the test remotes in `tests/test_afk*.py`. | design |

## Acceptance criteria
- [ ] A pytest test puts the home checkout on a branch `side`, runs the AFK run with a remote whose default branch is `main`, and finds `pr create --base main` in the `gh` stub calls. (R1)
- [ ] A pytest test leaves the home checkout behind `origin/main` and finds that the reviewer diff holds only the task's commits, not the commits between the checkout and `origin/main`. (R2)
- [ ] A pytest test pushes a new commit to the remote's default branch after the home checkout last fetched it. The diff base is that new commit's ancestry, so the fetch ran. (R3)
- [ ] A pytest test gives the remote a default branch named `trunk` and finds `pr create --base trunk`. (R4)
- [ ] A pytest test makes the default branch fetch fail and finds one `Blocked` log line in `STATE.md` that names the repo. (R5)
- [ ] The child-repo test in `tests/test_afk_repos.py` finds the child pull request base from the child remote's default branch, with the child checkout on another branch. (R6)
- [ ] The existing no-remote tests (`test_slice6_no_remote`) still pass. (R7)
- [ ] `afk.py --help` lists no base flag, and `grep -n base plugin/templates/afk.yml` finds no base key. (R8)
- [ ] A pytest test puts the home checkout on a branch `side` with an extra commit, starts a new task, and finds the task branch has no `side` commit and starts at `origin/main`. (R9, R6)
- [ ] A pytest test with no origin remote finds the new task branch starts at the home checkout HEAD. (R10)
- [ ] `uv run pytest` passes. (R1, R2, R3, R4, R5, R6, R7, R8, R9, R10)

## Open questions and answers
- Q1: Which branch is the pull request base? A: origin's default branch, looked up. (Jayson De los Reyes, D1, D4)
- Q2: Which commit is the diff base? A: the merge base with `origin/<default>`, fetched fresh. (Jayson De los Reyes, D2, D3)
- Q3: Can a person override the base? A: No. (Jayson De los Reyes, D6)
- Q4: Where does a new task branch start? A: at `origin/<default>`, fetched fresh. (Jayson De los Reyes, D7)

Approval: Jayson De los Reyes, 2026-11-30T13:15:08Z, "Approve, and also start new task branches at origin/<default>" (via the coordinator)
