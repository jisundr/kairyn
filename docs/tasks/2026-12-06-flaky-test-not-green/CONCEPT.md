---
task: 2026-12-06-flaky-test-not-green
stage: grill
summary: "afk.py runs the green done command twice; if the two exit codes differ, the run stops as flaky and names both."
---

# Concept: A test that passes only on re-run is flaky, not green

## Concept
At the green check of each slice, afk.py runs the done command two times (D1). If the two exit codes are different, the run stops, says "flaky" and gives the two exit codes (D1). The script does this: no new words go into BUILD.md or GATES.md, so no paid eval is necessary (D2). Script tests with pytest show it (D3). The budget is $5, and the owner must agree before a paid eval (D4).

## Decisions
- D1: afk.py runs the green done command two times. If the two results are different, the run stops with "flaky" and the two exit codes. (user)
- D2: Script only. No new stage words in BUILD.md or GATES.md: the script enforces the rule. So no paid eval. (user)
- D3: Script tests (pytest). (user)
- D4: Cost cap $5. Ask the owner before a paid eval. (user)

## Terms
| Term | Meaning |
|---|---|
| green check | The run of a slice's done command at its `feat(T<n>)` commit, in `afk.py build`. |
| flaky | The two runs of the green check give different exit codes. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-12-06T23:47:36Z, "Grill answers approved by the owner (Jayson De los Reyes), via the coordinator, 2026-12-07"
