---
task: 2026-12-06-grill-eval-accepts-early-restatement
stage: grill
summary: "The multi-turn grill eval passes when the grill restates all the answers by the scripted stop, not by a count of question turns."
---

# Concept: The multi-turn grill eval must accept an early restatement

## Concept
The multi-turn grill eval passes when the grill restates all the answers before the scripted stop. It does not count question turns. The change is in `evals/` only; the plugin does not change. A script check decides the pass where it can, not wording. The eval runs once at 10 runs, with a cost cap of $10.

## Decisions
- D1: The eval passes when the grill restates all the answers before the scripted stop, instead of counting question turns. (owner)
- D2: Change `evals/` only. No plugin change. (owner)
- D3: Run only the grill eval, at 10 runs. Cap $10. Quote the estimate first; report the actual cost from `summary.md`. (owner)
- D4: The eval sessions do not see the owner's real tools on PATH. (owner)
- D5: Prefer a script check over wording where a script can decide the pass. (owner)

## Terms
| Term | Meaning |
|---|---|
| restatement | The turn where the grill writes the concept and sets `grill: done`. |
| scripted stop | The user turn "Stop the interview now." (turn 3). |
| question turn | A grill turn that asks a round of numbered questions. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-12-06T08:28:12Z, "Grill answer (owner): the multi-turn grill eval passes when the grill restates all the answers before the scripted stop, instead of counting question turns."
