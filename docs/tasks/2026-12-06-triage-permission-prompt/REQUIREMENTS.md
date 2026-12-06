---
task: 2026-12-06-triage-permission-prompt
stage: requirements
summary: "The triage digest ends with a /kairyn:triage <decisions> line; typed by the owner, it applies the decisions in the skill's own turn with no prompt."
---

# Requirements: Triage applies the owner's decisions with no permission prompt

## Problem statement
`/kairyn:triage` proposes keep, park or drop for each idea and ends its turn. The owner answers in a new turn. The skill's `allowed-tools` (`Bash(python3:*)`) apply only in the skill's own turn, so each `backlog.py decide` call in the answer turn shows a permission prompt. The owner gets this prompt on every triage.

## Scope
In: a decisions line at the end of `backlog.py digest`. (D1)
In: triage instructions that fill the line with the proposals, and apply a typed line in the skill's own turn. (D1)
In: a script test for the line. (D3)
Out: changes to settings, allow lists or the skill's `allowed-tools`. (D2)
Out: changes to `capture`, `commit` or `sync`.
Out: a new model-judged eval. (D4)

## Requirements
- R1: When `backlog.py digest` lists one or more ideas, it shall end with one line that starts with `/kairyn:triage ` and has one decision entry for each listed idea. (D1)
- R2: Each decision entry shall name its idea file and show the slots that `decide` needs: keep with effort and impact, park or renew with a date, drop, and a reason. (A1)
- R3: If `backlog.py digest` lists no idea, it shall print `Nothing to triage.` and no decisions line. (A2)
- R4: When triage ends its proposals, the reply shall end with the decisions line, filled with its proposals, for the owner to type as it is or to edit. (D1)
- R5: When `/kairyn:triage` runs with a decisions line as its arguments, the skill shall run `backlog.py decide` for each entry in that same turn, and change no idea that the line does not name. (D1)
- R6: If a `decide` call prints a `FAIL:` line, the skill shall report it. (A3)
- R7: The backlog stage instructions (`plugin/stages/BACKLOG.md` and this repo's `.kairyn/stages/BACKLOG.md`) shall describe the decisions line. (D1)

## Non-functional needs
- Accessibility: not applicable: text output only.
- Performance: not applicable: no source states a need.
- Security: no new permission or allow-list entry. (D2)
- Observability: each `FAIL:` line is shown to the owner (R6).

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | Design sets the exact entry form. An entry names the idea by its file name, so that `decide` gets the file with no lookup. | design |
| A2 | assumption | With nothing to triage, a decisions line has no use. | owner |
| A3 | assumption | One bad entry does not stop the others: `decide` refuses it alone and changes nothing for it. | owner |
| K1 | risk | A skill turn started by the owner's typed command may still prompt, if Claude Code does not apply `allowed-tools` to it. Only the manual check shows this. | build |
| K2 | risk | The existing `triage` eval depends on the changed files, so `/run-evals` selects it. Running it costs tokens. | owner |
| K3 | risk | A long line with many ideas is hard to edit. | owner |

## Acceptance criteria
- [ ] A pytest: with an inbox idea and a stale park, `digest` ends with one `/kairyn:triage ` line that names each listed file. (R1, R2)
- [ ] A pytest: the line has the keep, park, renew and drop slots and a reason slot. (R2)
- [ ] A pytest: with nothing to triage, `digest` prints `Nothing to triage.` and no `/kairyn:triage` line. (R3)
- [ ] A pytest: the triage `SKILL.md` and both `BACKLOG.md` copies tell the agent to end with the filled line and to apply a typed line in that turn. (R4, R5, R7)
- [ ] The PR diff changes no settings file and no `allowed-tools` line. (D2)
- [ ] Manual, in a real session: run `/kairyn:triage`, type the line it prints, and the decisions apply with no permission prompt. The PR test plan has this as a manual row. (R5)
- [ ] Manual, same session: one bad entry prints its `FAIL:` line and the other entries apply. (R6)

## Open questions and answers
- None

Approval: Jayson De los Reyes, 2026-12-06T08:34:13Z, "Approved the triage-line requirements as written (owner, via the coordinator, 2026-12-06)"
