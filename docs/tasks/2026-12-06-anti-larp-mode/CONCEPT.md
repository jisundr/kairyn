---
task: 2026-12-06-anti-larp-mode
stage: grill
summary: "Slice 1: a script blocks a worker's result claim when this session's log does not show the named command ran and backs it."
---

# Concept: Anti-larp mode, slice 1: the evidence check

## Concept
A worker that claims a result ("tests pass", "fixed", "done") names the command that shows it (D2). A script reads the session log and checks that the command ran in this session and that its output backs the claim (D2). For "fixed", the log shows the command fail and then pass (D2). If not, the script blocks the claim and says what is missing (D2). The check is always on for kairyn workers and has script tests; `agent_mode` and coach are slice 2, not this task (D1, D3, D4).

## Decisions
- D1: The evidence side is always on for kairyn workers, in every mode: now, and after slice 2 adds `agent_mode`. (user)
- D2: A claim ("tests pass", "fixed", "done" and similar) names its command. A script checks the session log: the command ran in that session and its output backs the claim ("fixed": the failing case before and after). If not, the claim is blocked, and the block says what is missing. A wording-only rule is not enough: it must be a script check. (user)
- D3: Mostly script tests. Model-judged evals were planned only for coach holding back code (slice 2). (user)
- D4: This task is slice 1 only. Slice 2 (`agent_mode` coach/default, the Coding Challenges flow) is a later task. The owner approves each slice's requirements, design and PR. Budget about $30; ask before more or before a paid eval. (user)
- D5: Added by the owner at requirements approval, 2026-12-06: a command with an `rtk` or `rtk proxy` prefix matches the plain command, in both directions. (user)

## Terms
| Term | Meaning |
|---|---|
| worker | A Claude Code session that does kairyn work in a repo with `.kairyn/`. |
| claim | A sentence in the worker's final message that says a result: tests pass, fixed, done, or similar. |
| session log | The transcript JSONL of the worker's own session (`transcript_path`). |
| block | A Stop hook answer `{"decision": "block", "reason": ...}`: the worker cannot end its turn. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-12-06T08:22:56Z, "Grill answers approved by the owner (Jayson De los Reyes), via the coordinator, 2026-12-06"
