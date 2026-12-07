---
task: 2026-12-06-gate-executable-config
stage: requirements
summary: "afk.py stops an AFK run when a build commit changes a built-in executable-config path, until the owner approves that slice."
---

# Requirements: Flag agent edits to executable config

## Problem statement
A build session can change `.claude/` settings or hooks, `.github/workflows/`, git hooks, a `Makefile` or `package.json`. These files run commands, so a bad change runs code outside the review. Today the change goes to review like any other file. The afk.yml `approval:` list is empty by default, so no stop occurs.

## Scope
In: a built-in list of executable-config path globs in `afk.py`. (D1)
In: the backstop applies the built-in list and the afk.yml `approval:` list together. (D2, D3)
In: pytest script tests. (D4)
In: the `afk.py` docstring and `.harness/workflows/afk-run.md` name the built-in list. (A3)
Out: a way to remove a built-in path. (D3)
Out: a change to the design stage, so that design marks `(approval)` on these slices. The backstop stops the run without it. (A2)
Out: paths that the owner did not name, for example `.pre-commit-config.yaml` or a plugin `hooks/hooks.json`. afk.yml `approval:` can add them. (D1, D3)
Out: a new model-judged eval. (D4)

## Requirements
- R1: The afk.py backstop shall treat each built-in path glob as an approval glob, in each repo, with no afk.yml line. (D1)
- R2: The built-in list shall match `.claude/settings.json`, `.claude/settings.local.json`, files under `.claude/hooks/`, files under `.github/workflows/`, files under `.githooks/` and `.husky/`, and each `Makefile` and `package.json` at any folder depth. (D1, A1)
- R3: If a build commit changes a path that matches the built-in list, and its slice has no `Approval T<n>:` line in `BUILD.md`, then afk.py shall block the run before the next stage and name the path, the glob and the approve command. (D2)
- R4: When the owner runs `/kairyn:build <task> approve T<n> "<words>"` for that slice, the next run shall pass the backstop for that path. (D2)
- R5: Where afk.yml `approval:` lists globs, the backstop shall apply them and the built-in globs. (D3)
- R6: The backstop shall not block a change to a path that matches no built-in glob and no afk.yml glob. (D1)
- R7: The block message shall show if the glob is built in, so that the owner knows that afk.yml did not add it. (A4)

## Non-functional needs
- Accessibility: not applicable: text output only.
- Performance: not applicable: no source states a need.
- Security: an agent cannot change executable config without a human approval of its slice. (request)
- Observability: the block line in `STATE.md` names the path, the glob and the approve command. (R3)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | "Git hook folders" means `.githooks/` and `.husky/`. `.git/hooks/` is never in a commit. | owner |
| A2 | assumption | The stop is the existing backstop point: after the build stage, before gates. Build does not stop between slices. | owner |
| A3 | assumption | The afk.yml template does not change: a change to it needs a paid design eval. | owner |
| A4 | assumption | A built-in glob in the message reads `built-in`, an afk.yml glob reads as today. | design |
| K1 | risk | A change to `plugin/scripts/afk.py` makes the evals gate ask for a pass of the `build`, `gates`, `review` and `check` evals at the new hash. These evals cost tokens. The owner decides to run them or to accept the gate block. | owner |
| K2 | risk | A repo whose tasks change `package.json` often gets more stops. | owner |

## Acceptance criteria
- [ ] A pytest: with no afk.yml `approval:` line, a slice that changes `.github/workflows/ci.yml` blocks the run at gates, and the `STATE.md` line names the path, the glob and the approve command. (R1, R3, R7)
- [ ] A pytest: after `approve --slice T<n>`, the next run passes the backstop. (R4)
- [ ] A pytest: the built-in list matches each path in R2, and does not match `src/app.py` or `docs/Makefile.md`. (R2, R6)
- [ ] A pytest: with afk.yml `approval:` set to another glob, a change to a built-in path still blocks, and a change to the afk.yml glob blocks too. (R5)
- [ ] A pytest: a run that changes no listed path reaches review with no approval. (R6)
- [ ] `uv run pytest` passes, and the old backstop tests pass with no change. (R1-R7)

## Open questions and answers
- None

Approval: Jayson De los Reyes, 2026-12-06T23:53:58Z, "Approved the requirements as written, with A1 (.githooks/ and .husky/), A2 (stop at the existing backstop after build, before gates) and A3 (afk.yml template unchanged) confirmed (owner, via the coordinator, 2026-12-07)"
