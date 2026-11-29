---
task: 2026-11-29-status-checklist
stage: requirements
summary: "A Stop hook gives Claude the task calls that show the open kairyn task in the task list; /kairyn:tasks turns the tools on."
---

# Requirements: Show a live checklist of task status

## Problem statement
As D1 in `CONCEPT.md`. Done when the owner sees the current status as a checklist without asking. (D1)

## Scope
In: a script that works out the list and the task calls, run by a Stop hook. (D10, D11)
In: an opt-in `/kairyn:tasks` command and a session start hint. (D12)
In: a build watcher that wakes the session on stage and slice changes. (D13)
Out: the status line: no `statusLine` entry, no `/kairyn:statusline`. (D10)
Out: steps inside one turn, milestones, init, and Orca. (D2, D3, D5)

## Requirements
- R1: The script shall take the open task with the latest `updated`. An open task has a `STATE.md` with a `status` that is not `done`. (D6, A1)
- R2: While an AFK worktree exists for the task (`<git common dir>/kairyn/worktrees/<task>/`), the script shall read the task files there. (D13, A2)
- R3: The list shall have one item per stage in `stages`, in order: completed when done, in progress when current, else pending, each blocked by the stage before it. (D3)
- R4: While the task has `status: blocked`, the list shall have one in-progress item that names what waits on the owner: the file with `Approval: Jayson De los Reyes, 2026-11-29T08:08:48Z, "Yes, approved"` or `Decision: pending`, else the last log line, cut to 80 characters. (D3, A3)
- R5: While `DESIGN.md` lists slices `T<n>`, the list shall have one item per slice: completed when `BUILD.md` has a green exit, in progress and marked red when it has only a red exit, else pending, blocked by its `after:` slices. (D3)
- R6: When other open tasks exist, the list shall have one pending item `+N more open kairyn tasks`. (D6)
- R7: When a session's turn ends and the list differs from the last list given to that session, the Stop hook shall block the stop once with a reason that lists the exact task calls. It then records the list. (D11)
- R8: When a session has no recorded list, such as a new or cleared session, the calls shall create the whole list. (D11)
- R9: If `stop_hook_active` is true, the list did not change, or `KAIRYN_MILESTONES=off` (an `afk.py` session), the Stop hook shall not block. (A4)
- R10: If a task file is missing or not in the expected format, the script shall use the items it can, and the hook shall exit 0 with no traceback. (A5)
- R11: When the user runs `/kairyn:tasks` and no settings file sets `CLAUDE_CODE_ENABLE_TODO_TOOLS`, the command shall add it as `"1"` under `env` in `.claude/settings.local.json`. It keeps other keys, creates the file if missing, and writes no other file. (D12)
- R12: If a settings file already sets the variable, the command shall change no file and say where it is set. (D12)
- R13: When a session starts in a repo with `.kairyn/`, and the variable is not `1`, the SessionStart hook shall show the user one line that names `/kairyn:tasks`. (D12)
- R14: When `/kairyn:build` starts the run, the build skill shall start a watcher with the Monitor tool. The watcher prints one line only when a stage or a slice item changes, and ends when the run ends. (D13)

## Non-functional needs
- Accessibility, security: not applicable: no source states a need.
- Performance: the Stop hook ends in under 1 second, as the plugin hooks do. (ADR 0017)
- Compatibility: standard library only, on a plain `python3` 3.9, as milestones. (ADR 0017)
- Size: each changed skill and command stays within its budget in `.harness/budgets.yml`. No stage file changes. (D11)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | An open task is any `docs/tasks/*/STATE.md` with `status` not `done`. | owner |
| A2 | assumption | The worktree copy wins because `afk.py` updates `STATE.md` there. | owner |
| A3 | assumption | The approval file names what waits; else the last log line gives the reason. | owner |
| A4 | assumption | One block per turn end at most, so a model that skips the calls never loops. | owner |
| A5 | assumption | A hook never shows an error trace; a bad file gives fewer items. | owner |
| K1 | risk | The model applies the calls; a skipped call leaves the list stale until the next change. | design |
| K2 | risk | The docs give no task tool fields and no `/clear` behavior. | design |
| K3 | risk | The docs do not say that a settings `env` entry turns the tools on; the eval checks it. | design |
| K4 | risk | New evals and reruns cost tokens. | owner |

## Acceptance criteria
- [ ] Script tests: two open tasks give the newer one and `+1 more open kairyn tasks`; no open task gives no items. (R1, R6)
- [ ] A test with a task in the AFK worktree uses the worktree's stage. (R2)
- [ ] A blocked design task gives grill and requirements completed, design in progress, and an item that names `DESIGN.md`. (R3, R4)
- [ ] Three slices with T1 green and T2 red give T1 completed, T2 red in progress, T3 pending blocked by its `after:`. (R5)
- [ ] Hook tests on a real Stop payload: a changed list blocks once with the calls; the same list, `stop_hook_active`, or `KAIRYN_MILESTONES=off` does not block; a new session id gets create calls for every item. (R7, R8, R9)
- [ ] A broken `STATE.md` exits 0 with no traceback. (R10)
- [ ] Command tests: no variable set adds it and keeps other keys; a set variable changes no file. (R11, R12)
- [ ] A SessionStart test shows the hint only when `.kairyn/` exists and the variable is not `1`. (R13)
- [ ] A watcher test prints one line per stage or slice change, none for other log lines, and ends when the run ends. (R14)
- [ ] An eval session with the tools on applies the calls, and its task list matches the script's list. (R7, R8)
- [ ] The Stop hook ends in under 1 second on 20 task folders, on plain `python3` 3.9. (R7)

## Open questions and answers
- None: the concept answers each one.

Approval: Jayson De los Reyes, 2026-11-29T08:08:48Z, "Yes, approved"
