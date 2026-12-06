---
task: 2026-12-06-decide-checks-status
stage: requirements
summary: "backlog.py decide refuses a decision the idea's status does not allow: one FAIL: line names the status and the allowed decisions."
---

# Requirements: backlog.py decide checks the current status

## Problem statement
`backlog.py decide` accepts any decision on any idea. keep on a committed or dropped idea sets it back to triaged and adds a `README.md` row. renew works on an idea that is not parked. A wrong decision silently reopens or changes an idea that the owner already closed.

## Scope
In: a status check in `backlog.py decide`, before any write (request, D1, D2).
In: pytest tests in `tests/test_backlog.py` for each refused and each allowed status and decision pair (D4).
In: the `backlog.py` docstring line that describes decide (A1).
Out: an override flag (D3).
Out: model-judged evals (D4).
Out: changes to `capture`, `digest`, `commit`, `sync` and `hook`.
Out: changes to the stage file `BACKLOG.md` and the triage skill (A2).

## Requirements
- R1: When decide gets keep, park or drop for an idea with status inbox or triaged, the CLI shall record the decision as it does now. (D1)
- R2: When decide gets renew, keep or drop for an idea with status parked, the CLI shall record the decision as it does now. (D1, D5)
- R3: When decide gets a decision that the idea's current status does not allow, the CLI shall print one `FAIL:` line, exit 1 and change no file. (D2)
- R4: The `FAIL:` line of R3 shall name the idea, its current status and the decisions that status allows, or say that it allows none. (D2)
- R5: The CLI shall have no flag that skips the status check. (D3)

## Non-functional needs
- Accessibility: not applicable: CLI text output only, no source states a need.
- Performance: not applicable: no source states a need.
- Security: not applicable: no source states a need.
- Observability: one `FAIL:` line per refusal (R3, R4). (D2)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | The `backlog.py` docstring that describes decide changes to state the status rule. It is the script's help text. | design |
| A2 | assumption | `BACKLOG.md` and the triage skill stay as they are: a refused decision prints `FAIL:`, and the stage already says to report each `FAIL:` line. A stage change needs an eval, and D4 rules out evals. | Jayson De los Reyes |
| A3 | assumption | An idea with no status, or with a status outside the stage's list, allows no decision. | Jayson De los Reyes |
| A4 | assumption | The status check runs after the existing file and front matter checks, so a missing idea still gets its current `FAIL:` line. | design |
| K1 | risk | `digest` lists a parked idea past its `review_by`, and triage step 2 proposes keep, park or drop for it. park on a parked idea is refused: the owner uses renew. D5 keeps keep and drop open for it. | Jayson De los Reyes |
| K2 | risk | An existing test decides on an idea in a status that D1 now refuses. That test then fails and changes with this task. | build |

## Acceptance criteria
- [ ] A pytest runs keep, park and drop on an inbox idea and on a triaged idea, and each exits 0 with the expected status. (R1)
- [ ] A pytest runs renew, keep and drop on a parked idea, and each exits 0 with the expected status. (R2)
- [ ] A pytest runs each refused pair: park on parked; keep, park and drop on committed and dropped; renew on inbox, triaged, committed and dropped. Each exits 1, prints exactly one line that starts with `FAIL:`, and the idea file and `README.md` stay byte for byte the same. (R3)
- [ ] In each refused case of the pytest above, the `FAIL:` line contains the idea path, the current status, and the allowed decisions, or "no decision" for committed and dropped. (R4)
- [ ] A pytest checks that `decide --help` lists no flag besides `--root`, `--reason`, `--by`, `--effort` and `--impact`. (R5)
- [ ] `uv run pytest` passes. (R1, R2, R3, R4, R5)

## Open questions and answers
- Q1: Which decisions does each status allow? A: inbox and triaged allow keep, park and drop; parked allows renew, keep and drop. (Jayson De los Reyes, D1, D5)
- Q2: Is there an override? A: No. (Jayson De los Reyes, D3)

Approval: Jayson De los Reyes, 2026-12-06T08:34:20Z, "Requirements approved by the owner, via the coordinator, 2026-12-06, with one change to D1: a parked idea also allows keep and drop"
