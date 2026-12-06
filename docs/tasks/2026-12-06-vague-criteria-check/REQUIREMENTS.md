---
task: 2026-12-06-vague-criteria-check
stage: requirements
summary: "A plugin script fails acceptance criteria with a vague word and no number, limit or unit, at AFK readiness and at requirements approval."
---

# Requirements: A script flags vague words in acceptance criteria

## Problem statement
The requirements stage asks for criteria a reviewer can verify. No check catches "fast", "easy" or "intuitive" in a criterion. A reviewer cannot verify "the page loads fast". The eval-side STE check flags hedges, not vague words.

## Scope
In: a script in `plugin/scripts/` that checks the acceptance criteria of one REQUIREMENTS.md. (D1, D2, D4)
In: the check at AFK readiness and at requirements approval. (D3)
In: pytest tests, and the `.harness` docs for readiness and the Stop hook. (D5)
Out: any change to the wording in `plugin/stages/` or `.kairyn/stages/`. (D5)
Out: a paid eval. (D5, D6)
Out: vague words outside `## Acceptance criteria`, for example in requirements or non-functional needs.
Out: hedge words (*should*, *may*); the STE check covers them.

## Requirements
- R1: The criteria script shall read each criterion under `## Acceptance criteria` in a REQUIREMENTS.md. (request)
- R2: If a criterion has a vague word from the D1 list, or an obvious form of it, and no number, limit or unit, the criteria script shall print one FAIL line for that word. (D1, D2, A1)
- R3: The FAIL line shall name the file, the criterion number, the criterion text and the vague word. (D4)
- R4: When any criterion fails, the criteria script shall exit 1; else it shall exit 0 and print nothing. (A4)
- R5: The criteria script shall not count text in code spans or the trailing requirement references, for example `(R1)`. (A2)
- R6: When `afk.py` checks readiness, it shall block the run if the task's REQUIREMENTS.md has a failing criterion, and log each FAIL line. (D3)
- R7: When a session stops, the Stop hook shall block the stop with the FAIL lines of each task REQUIREMENTS.md that has `Approval: Jayson De los Reyes, 2026-12-06T23:56:17Z, "The owner (Jayson De los Reyes, 2026-12-07) approved the requirements with one change to A1: also match the obvious forms of the listed words."`. (D3, A3)
- R8: The criteria script shall use the Python standard library only and run on Python 3.9. (A5)

## Non-functional needs
- Accessibility: not applicable: no user interface.
- Performance: not applicable: no source states a need.
- Security: not applicable: the script reads local files only and runs no commands.
- Observability: each FAIL line names the file, criterion and word (R3). (D4)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | A word matches as a whole word, in any case, in its D1 form or an obvious form: the -er, -est and -ly forms, for example `faster`, `fastest`, `quickly`, `easier`, `easily`, `simpler`, `simply`, `efficiently`, `robustly`, `seamlessly`, `flexibly`. `more efficient` matches by its D1 word. The owner chose this on 2026-12-07. | Jayson De los Reyes |
| A2 | assumption | A number is a digit or a number word one to ten. A limit is: at most, at least, no more than, less than, fewer than, more than, under, below, over, above, within, up to. A unit is: ms, s, sec, seconds, minutes, hours, %, KB, MB, GB, steps, clicks, lines, tokens. | Jayson De los Reyes |
| A3 | assumption | "At requirements approval" means a Stop hook. The stage text does not change (D5), so a script must find the moment. The hook blocks the stop that asks for approval, so the owner never approves a failing criterion. | Jayson De los Reyes |
| A4 | assumption | The script also has a command line: `criteria.py check <REQUIREMENTS.md>`, so a person can run it by hand. | design |
| A5 | assumption | Consumers run plugin scripts with a plain `python3`, 3.9 on macOS, as `backlog.py` states. | build |
| K1 | risk | The Stop hook blocks a session again and again if the agent cannot fix a criterion. The design limits the blocks. | design |
| K2 | risk | An old task's REQUIREMENTS.md with a vague criterion now blocks its AFK run at readiness. The fix is to edit the criterion. | Jayson De los Reyes |

## Acceptance criteria
- [ ] For each of the 10 D1 words, a criterion with that word and no number, limit or unit gives exactly 1 FAIL line, and the script exits 1. (R1, R2, R4)
- [ ] The criteria `The page loads fast, under 2 s` and `Setup is easy: at most 3 steps` give no FAIL line, and the script exits 0. (R2, R4)
- [ ] The FAIL line for criterion 2 `The CLI is intuitive (R3)` holds the file path, `criterion 2`, the criterion text and the word `intuitive`. (R3)
- [ ] The criterion `` `--fast` flag sets the mode (R1) `` gives no FAIL line, and `The UI is simple (R12)` gives 1 FAIL line. (R5)
- [ ] Each of the forms `faster`, `fastest`, `quickly`, `quicker`, `easily`, `easier`, `simpler`, `simply`, `efficiently`, `robustly`, `seamlessly`, `flexibly` in a criterion with no number, limit or unit gives exactly 1 FAIL line that names the form. (R2)
- [ ] A vague word in `## Requirements` and not in `## Acceptance criteria` gives no FAIL line. (R1)
- [ ] An `afk.py` run on a task with a failing criterion logs `Blocked: readiness:` with the FAIL text in STATE.md, and starts no `claude` call. (R6)
- [ ] The Stop hook, with a REQUIREMENTS.md that has `Approval: Jayson De los Reyes, 2026-12-06T23:56:17Z, "The owner (Jayson De los Reyes, 2026-12-07) approved the requirements with one change to A1: also match the obvious forms of the listed words."` and a failing criterion, prints `{"decision": "block"}` JSON with the FAIL line; with no failing criterion it prints nothing. (R7)
- [ ] The Stop hook blocks at most 1 time in a row for the same FAIL lines (`stop_hook_active` set: no block). (R7, K1)
- [ ] `uv run pytest` exits 0, and the script imports no module outside the standard library. (R8)

## Open questions and answers
- Q1: Which words are vague? A: the D1 list. (owner)
- Q2: When does a vague word pass? A: with a number, limit or unit. (owner)

Approval: Jayson De los Reyes, 2026-12-06T23:56:17Z, "The owner (Jayson De los Reyes, 2026-12-07) approved the requirements with one change to A1: also match the obvious forms of the listed words."
