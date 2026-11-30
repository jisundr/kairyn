---
task: 2026-11-30-commit-idea-before-close
stage: requirements
summary: "Requirements approval sets the source idea to committed; close warns on and keeps a matching idea that is not committed."
---

# Requirements: Close keeps an idea that was never committed

## Problem statement
Close deletes only an idea with `status: committed` (close.py:231). A task can start from an idea without `backlog.py commit`. Then the idea keeps `inbox` or `triaged` after the task merges. Close keeps it and prints nothing about it. The idea stays in the backlog as open work that is already done.

## Scope
In: set the source idea to `committed` when the owner approves the task's requirements. (D1)
In: a close warning for a matching idea that is not committed, and the idea stays. (D2)
Out: a change to which ideas close deletes. Close still deletes only `committed` ideas and the `dropped` ideas it deletes now.
Out: a change to `backlog.py commit`, triage or capture.

## Requirements
- R1: When the owner approves a task's `REQUIREMENTS.md`, kairyn shall set the task's source idea to `status: committed`. (D1)
- R2: When kairyn sets a source idea to `committed` at requirements approval, it shall append a `[commit]` log line that names the owner and the task folder, and remove the idea's `docs/backlog/README.md` row. (D1, A2)
- R3: If the source idea already has `status: committed`, kairyn shall not change the idea file. (D1)
- R4: If the source idea has `status: dropped`, or the task has no source idea, kairyn shall change no idea file. (A1)
- R5: When close runs on a task, and an idea links or matches the task but has a status other than `committed` or `dropped`, close shall keep the idea and print one warning line that names the idea file, the task and the status. (D2)
- R6: The close stage shall report each such warning line to the user as an idea to commit or delete by hand. (D2)
- R7: The step that sets the source idea to `committed` shall be a script in `plugin/scripts/`, not a model instruction alone. (CLAUDE.md, "Script what must always work")

## Non-functional needs
- Accessibility: not applicable: command line text only.
- Performance: not applicable: no source states a need.
- Security: not applicable: the scripts write only to `docs/backlog/`.
- Observability: each idea change prints one line; each close warning is one line. (D2)
- Compatibility: the scripts use the standard library only and run on python3 3.9. (backlog.py, close.py docstrings)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | The source idea is the idea that the task's `STATE.md` names (`Idea: docs/backlog/<file>`), else an idea that links `tasks/<task>/` or has the task's slug, as close.py matches it. Statuses `inbox`, `triaged` and `parked` become `committed`; `dropped` stays. | Jayson De los Reyes |
| A2 | assumption | The `[commit]` log line and README row removal follow `backlog.py commit`, so a committed idea looks the same however it was committed. | Jayson De los Reyes |
| K1 | risk | Approval lines are written by the model (`_approval.md`). If the approval step skips the script, R1 fails. Design must make the script run reliably. | design |
| K2 | risk | A stage instruction change (approval or close) needs an eval first ("evals before instructions"). | design |

## Acceptance criteria
- [ ] A pytest: a task whose `STATE.md` names a `triaged` idea; after requirements approval the idea has `status: committed`, one `[commit]` line naming the owner and task, and no README row. (R1, R2)
- [ ] A pytest: an `inbox` idea and a `parked` idea that match a task become `committed` the same way. (R1, R4)
- [ ] A pytest: an idea that is already `committed` is byte-for-byte unchanged; a `dropped` idea is unchanged; a task with no idea changes no file. (R3, R4)
- [ ] A pytest: close on a done task with a matching `triaged` idea keeps the idea file and prints one line with the file, the task and `triaged`. (R5)
- [ ] A pytest: close still deletes a matching `committed` idea and prints no such warning for it. (R5)
- [ ] `.kairyn/stages/CLOSE.md` and `plugin/stages/CLOSE.md` tell the close stage to report each warning line. (R6)
- [ ] The commit-at-approval write is in a `plugin/scripts/` script that a pytest runs. (R7)
- [ ] `uv run pytest` passes. (R1-R7)

## Open questions and answers
- Q1: Does close delete an uncommitted matching idea? A: No. Close warns and keeps it. (owner, D2)

Approval: Jayson De los Reyes, 2026-11-30T13:18:41Z, "Approve"
