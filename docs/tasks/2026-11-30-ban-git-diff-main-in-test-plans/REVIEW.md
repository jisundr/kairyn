---
task: 2026-11-30-ban-git-diff-main-in-test-plans
stage: review
summary: "afk.py fails a bare main diff in the DESIGN.md Test plan at readiness and in the design gate; pytest passes; evals skipped by the owner."
---

# Review: Ban git diff main in Test plan commands

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 `git diff main -- x.py` gives one problem naming `origin/main` and the merge base | `tests/test_afk_bare_main.py::test_problems_git_diff_main` |
| AC2 `main...HEAD` and `main..HEAD` each give one problem | `tests/test_afk_bare_main.py::test_problems_bare_main_ranges` |
| AC3 `origin/main...HEAD`, the merge base and "the main checkout" give none | `tests/test_afk_bare_main.py::test_problems_allow_remote_merge_base_and_prose` |
| AC4 a bare main in a `Done:` command gives none | `tests/test_afk_bare_main.py::test_problems_read_only_the_test_plan` |
| AC5 readiness blocks, runs no session, logs the problem | `tests/test_afk_bare_main.py::test_readiness_blocks_a_bare_main_test_plan` |
| AC6 the design gate fails a bare main row | `tests/test_afk_bare_main.py::test_design_gate_fails_a_bare_main_test_plan` |
| AC7 `uv run pytest` passes | `uv run pytest`: see the pull request |

## Gates
- evals: skipped by the owner's choice ("Skip evals, pytest only", Jayson De los Reyes via the coordinator, 2026-11-30). `plugin/scripts/afk.py` is a dependency of the `build`, `gates` and `review` evals. Their last cost: about $9 for 10 runs each, above the $5 cap.
- The AFK gates did not run: the build was by hand on `feat/ban-git-diff-main`. `uv run pytest` and `claude plugin validate plugin` ran.

## Risky files
- `plugin/scripts/afk.py`: readiness now blocks every `/kairyn:build` at `stage: build` whose Test plan has a bare main. A false match stops good work.

## Findings
- F1: `git diff HEAD main` was not found: the regex took only options before `main`. Fixed: it reads any argument in the same command.
- F2: The shipped consumer doc `plugin/harness/.harness/workflows/afk-run.md` does not name the rule. It is at its budget (800/800) and is an eval dependency. Left out; the block message says the fix.

Decision: pending
