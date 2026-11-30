---
task: 2026-11-30-ban-git-diff-main-in-test-plans
stage: requirements
summary: "afk.py fails a DESIGN.md Test plan command that diffs against a bare local main, before build and in the design gate."
---

# Requirements: Ban git diff main in Test plan commands

## Problem statement
A Test plan command such as `git diff main` compares with the local `main` branch. If the local `main` is stale, the check fails or passes for reasons outside the change. The 2026-11-28 split-design-stage review found this. No script stops it now.

## Scope
In: a lint rule in `plugin/scripts/afk.py` that reads the `## Test plan` section of `DESIGN.md`. (D1, D2)
In: the rule runs in the readiness step of `/kairyn:build`, the first scripted step after design approval. (D4, A1)
In: the rule also runs in the `design` review gate. (D1)
In: the failure message names `origin/main` and the merge base. (D3)
In: the `afk-run.md` harness doc and the `_slices.md` stage rule name the rule. (A3)
Out: other `DESIGN.md` sections, such as the `Done:` commands in `## Tasks`. (A2)
Out: `REQUIREMENTS.md` acceptance criteria. (A2)
Out: other stale refs, such as a bare `master` or `develop`. (A2)

## Requirements
- R1: If a `## Test plan` line of `DESIGN.md` has `git diff main` with a bare `main`, the afk.py lint shall report one problem for that line. (D2)
- R2: If a `## Test plan` line of `DESIGN.md` has `main...` or `main..` with a bare `main`, the afk.py lint shall report one problem for that line. (D2)
- R3: The afk.py lint shall not report `origin/main`, `upstream/main`, a merge base command, or the word main in text that is not a range or a `git diff` argument. (D2)
- R4: The problem message shall quote the line's bare main text and tell the author to use `origin/main` or the merge base, `git merge-base HEAD origin/main`. (D3)
- R5: When `/kairyn:build` starts a task at `stage: build` and the lint reports a problem, afk.py shall block before the first build session and log each problem in `STATE.md`. (D4, A1)
- R6: When the `design` review gate runs and the lint reports a problem, the gate shall fail with each problem. (D1)
- R7: The afk.py lint shall not read a section of `DESIGN.md` other than `## Test plan`. (A2)

## Non-functional needs
- Accessibility: not applicable: no user interface.
- Performance: not applicable: no source states a need. The lint reads one file.
- Security: not applicable: the lint reads text and runs no command.
- Observability: each problem is one line in the `STATE.md` log or `GATES.md`, as other gate problems are. (R5, R6)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | "Checked when the design is approved" means the readiness step of `/kairyn:build`: approval happens in chat and no script runs there. The design gate catches a later edit. | Jayson De los Reyes |
| A2 | assumption | Only the `## Test plan` section is in scope, as the request says. A bare main in `Done:` commands stays allowed. | Jayson De los Reyes |
| A3 | assumption | A changed workflow updates its `.harness` doc in the same commit (repo rule). | design |
| K1 | risk | A false positive blocks a good design, for example prose that says "the main checkout". The rule matches only `git diff main` and `main..`/`main...` ranges. | design |
| K2 | risk | A design approved before this change has a bare main in its Test plan. Its next `/kairyn:build` blocks. The message says how to fix it. | Jayson De los Reyes |

## Acceptance criteria
- [ ] A pytest case: a Test plan row with `git diff main -- x.py` gives one problem that names `origin/main` and the merge base. (R1, R4)
- [ ] A pytest case: Test plan rows with `main...HEAD` and with `main..HEAD` each give one problem. (R2)
- [ ] A pytest case: rows with `git diff origin/main...HEAD`, `$(git merge-base HEAD origin/main)` and the text "the main checkout" give no problem. (R3)
- [ ] A pytest case: a bare `git diff main` in a `Done:` command under `## Tasks` gives no problem. (R7)
- [ ] A pytest case: `afk.py` on a task at `stage: build` whose Test plan has `git diff main` exits blocked, runs no build session and logs the problem in `STATE.md`. (R5)
- [ ] A pytest case: the `design` review gate fails with the problem when `DESIGN.md` gets a bare main Test plan row after build starts. (R6)
- [ ] `uv run pytest` passes. (R1, R2, R3, R4, R5, R6, R7)

## Open questions and answers
- Q1: Where does "checked when the design is approved" run? A: In the readiness step of `/kairyn:build`, and again in the `design` review gate (A1). (Jayson De los Reyes, confirmed with the approval)

Approval: Jayson De los Reyes (via the coordinator), 2026-11-30T13:18:34Z, "Approve"
