---
task: 2026-11-29-status-checklist
stage: requirements
summary: "Show the open kairyn task as a checklist in the status line; an opt-in /kairyn:statusline writes the setting and never replaces one."
---

# Requirements: Show a live checklist of task status

## Problem statement
As D1 in `CONCEPT.md`: the owner asks for status again and again to see what a kairyn task does. `STATE.md` has the facts, but nothing shows them. Done when the owner sees the current status as a checklist without asking. (D1)

## Scope
In: a status line script that prints the checklist of the open task that changed last. (D3, D4, D6)
In: an opt-in `/kairyn:statusline` command that writes the `statusLine` entry. (D7, D8, D9)
Out: steps inside one turn; Claude Code's to-do list shows them. (D3)
Out: changes to milestones; the script does not read or write the milestones log. (D5)
Out: changes to init. (D7)
Out: other surfaces, such as Orca, hook messages or another session. (D2, D4)

## Requirements
- R1: When Claude Code runs the status line, the script shall print the checklist of the open task with the latest `updated`. An open task has a `STATE.md` with a `status` that is not `done`. (D6, A1)
- R2: While an AFK worktree exists for the task (`<git common dir>/kairyn/worktrees/<task>/`), the script shall read the task files from that worktree. (CONCEPT open branch, A2)
- R3: The script shall print one row with the task name and each stage in its `stages`, in order, each marked done, current or waiting. (D3)
- R4: While the task has `status: blocked`, the script shall print one row that names what waits on the owner. That is the task file with `Approval: Jayson De los Reyes, 2026-11-29T07:48:09Z, "Yes, approved"` or `Decision: pending`, else the last log line, cut to fit. (D3, A3)
- R5: While `DESIGN.md` lists slices `T<n>`, the script shall print one row with each slice marked waiting, red or green from `BUILD.md`. (D3)
- R6: When other open tasks exist, the script shall add `+N more` with their count. (D6)
- R7: When no open task exists, the script shall print one line: `no open task`. (D6)
- R8: If a task file is missing or not in the expected format, the script shall print the rows it can, and exit 0 with no traceback. (A4)
- R9: When the user runs `/kairyn:statusline` and no settings file sets `statusLine`, the command shall add a `statusLine` entry with the script and `refreshInterval: 10` to `.claude/settings.local.json`. It keeps all other keys, and creates the file if it is missing. (D7, D9, A5)
- R10: If a user, project or local settings file already sets `statusLine`, the command shall change no file. It prints one line that the user can add to their own status line script. (D8, A5)
- R11: The command shall write no file but `.claude/settings.local.json`. (D7)

## Non-functional needs
- Accessibility, security: not applicable: no source states a need.
- Performance: the script ends in under 1 second, as the plugin hooks do (ADR 0017). (A6)
- Compatibility: standard library only; it runs on a plain `python3` 3.9. (A7)
- Observability: the checklist is itself the observability need. (D1)
- Size: the command stays within its token budget in `.harness/budgets.yml`. (A8)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | An open task is any `docs/tasks/*/STATE.md` with `status` not `done`. | owner |
| A2 | assumption | The worktree copy wins because `afk.py` updates `STATE.md` there during a build. | owner |
| A3 | assumption | The approval file names what waits; else the last log line gives the block reason. | owner |
| A4 | assumption | A status line never shows an error trace; a bad file shows fewer rows. | owner |
| A5 | assumption | A `statusLine` in user settings counts as set: a local entry hides it, which is a replace. | owner |
| A6 | assumption | Under 1 second, because Claude Code cancels a script that runs when the next refresh starts. | design |
| A7 | assumption | Consumers run the plugin scripts with a plain `python3` 3.9, as milestones does. | design |
| A8 | assumption | `/kairyn:statusline` is a command or a skill; design picks. | design |
| K1 | risk | The docs do not say that `${CLAUDE_PLUGIN_ROOT}` works in a `statusLine` command. A full path to the plugin cache can break after an upgrade. | design |
| K2 | risk | A narrow terminal cuts long rows. | design |
| K3 | risk | A new command and stage text can need new evals, which cost tokens. | owner |

## Acceptance criteria
- [ ] Script tests on fixture task folders: two open tasks print the newer one and `+1 more`; no open task prints `no open task`. (R1, R6, R7)
- [ ] A test with a task in `<git common dir>/kairyn/worktrees/<task>/` shows the worktree's stage, not the home checkout's. (R2)
- [ ] A test task at `stage: design`, `status: blocked`, `Approval: Jayson De los Reyes, 2026-11-29T07:48:09Z, "Yes, approved"` in `DESIGN.md` prints the stage row with grill and requirements done and design current, and a row that names `DESIGN.md`. (R3, R4)
- [ ] A test with three slices and `BUILD.md` rows for T1 green and T2 red prints T1 green, T2 red, T3 waiting. (R5)
- [ ] A test with a broken `STATE.md` exits 0 with no traceback. (R8)
- [ ] Command tests: no `statusLine` anywhere adds the entry with `refreshInterval: 10` and keeps other keys; a set `statusLine` in user, project or local settings changes no file and prints one line. (R9, R10, R11)
- [ ] The script ends in under 1 second on a repo with 20 task folders. (A6)
- [ ] The `consumer install` CI job runs the script with plain `python3` 3.9 and 3.13, and it exits 0. (A7)

## Open questions and answers
- None. The concept answers each question; the rest are assumptions above.

Approval: Jayson De los Reyes, 2026-11-29T07:48:09Z, "Yes, approved"
