---
task: 2026-12-06-decide-checks-status
stage: grill
summary: "backlog.py decide checks the idea's current status and refuses a decision that status does not allow, with one FAIL: line."
---

# Concept: backlog.py decide checks the current status

## Concept
`backlog.py decide` reads the idea's current status before it changes anything (D1). keep, park and drop work on an inbox or triaged idea; renew, keep and drop work on a parked idea (D1, D5). Any other decision stops with one `FAIL:` line that names the current status and the decisions it allows, and changes nothing (D2). There is no override flag (D3). pytest script tests verify it; no model-judged eval (D4).

## Decisions
- D1: keep, drop and park work only on an inbox or triaged idea. renew works only on a parked idea. (user)
- D2: Any other decision stops with one `FAIL:` line. The line names the idea's current status and the decisions that status allows. (user)
- D3: No override flag. (user)
- D4: Script tests only (pytest). No model-judged evals. Cost cap $5; ask the owner before any paid eval. (user)

- D5: Changed by the owner on 2026-12-06 at requirements approval: a parked idea also allows keep and drop. So parked allows renew, keep and drop. This extends D1. (user)

## Terms
| Term | Meaning |
|---|---|
| decision | One of keep, park, renew or drop, given to `backlog.py decide`. |
| current status | The `status` field in the idea's front matter before decide runs. |
| allowed decisions | The decisions D1 permits for a current status: inbox and triaged allow keep, park and drop; parked allows renew, keep and drop (D5); any other status allows none. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-12-06T08:26:27Z, "Grill answers approved by the owner, via the coordinator, 2026-12-06"
