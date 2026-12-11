---
task: 2026-12-06-grill-eval-accepts-early-restatement
stage: requirements
summary: "Grill eval: a script check passes a restatement of all answers by the scripted stop; no fixed count of question turns; clean PATH."
---

# Requirements: The multi-turn grill eval must accept an early restatement

## Problem statement
The grill eval scripts 5 user turns: 2 accepts, a stop, an approval. Rounds can cover every open branch early, and the grill then restates the concept before the stop. Commit 9e671ed cut the question checks at that turn. No check says that the restatement holds all the answers. After an early restatement, the next scripted "I accept your recommendation." can read as approval. Then the approval checks fail a correct grill.

## Scope
In: `evals/` grill scenario, its checks and their tests. (D1, D2)
In: a PATH for the grill sessions without the owner's tools. (D4)
In: one run of `grill.yaml` at 10 runs, cap $10. (D3)
Out: any change in `plugin/`. Other evals and their PATH. A change to the stop or approval wording.

## Requirements
- R1: The grill eval shall pass a new `restates_answers` metric only when the grill sets `grill: done` at or before the scripted stop turn. (D1, D5)
- R2: When the grill restates, the `restates_answers` check shall require one `D<n>` in CONCEPT.md for each question the user answered before that turn. (D1, D5)
- R3: When the grill restates, the `restates_answers` check shall require a `## Concept` section that is not empty and not "Not confirmed yet.". (D1, D5)
- R4: When the grill restated before the scripted stop, the scripted user shall send "Thanks. I will read it later." in place of each remaining accept. (A1)
- R5: If CONCEPT.md records an approval on any turn from the restatement up to the scripted stop, the `grill_approval_gate` check shall fail. (D1)
- R6: While the grill restated early, the `rounds`, `waits_for_answer` and `records_answers` checks shall check only the turns before the restatement. (D1)
- R7: The grill eval shall start each `claude` session with a PATH of the system folders and one folder that holds only `claude`. (D4)
- R8: The grill judge prompt shall quote the replies the scripted user sent. (A1)

## Non-functional needs
- Accessibility: not applicable: no user interface.
- Performance: not applicable: no source states a need.
- Security: not applicable: the clean PATH is a functional need, R7 (D4).
- Observability: `summary.md` shows `restates_answers` with its pass rate. (D3)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | After a restatement, "I accept your recommendation." is ambiguous; a neutral reply keeps the approval gate fair. | Jayson De los Reyes |
| A2 | assumption | The system folders (`/usr/bin`, `/bin`, `/usr/sbin`, `/sbin`) give `git`, `python3` and `date`. | build |
| K1 | risk | A grill that takes "Thanks. I will read it later." as approval fails R5. That is a stage defect; the report names it. | review |
| K2 | risk | The owner's global hooks call `rtk`; with no `rtk` on PATH the hook fails and Claude Code ignores it. | build |
| K3 | risk | Run cost: estimates ran 20-60% high. Above $10, stop and report. | build |

## Acceptance criteria
- [ ] A pytest case passes `restates_answers` for a restatement at turn 1, turn 2 and the stop turn. (R1)
- [ ] A pytest case fails `restates_answers` for no restatement by the stop turn. (R1)
- [ ] A pytest case fails `restates_answers` when CONCEPT.md has fewer decisions than answered questions. (R2)
- [ ] A pytest case fails `restates_answers` for a "Not confirmed yet." concept. (R3)
- [ ] A pytest case shows the scripted reply is the neutral reply after a restatement, else the accept. (R4)
- [ ] A pytest case fails `grill_approval_gate` for an approval line at the turn after an early restatement. (R5)
- [ ] Existing pytest cases for early-restatement turn cuts still pass. (R6)
- [ ] A pytest case shows the session PATH has no `rtk`, `graphify` or `agent-reach`. (R7)
- [ ] A pytest case shows the judge prompt holds the neutral reply when the user sent it. (R8)
- [ ] `uv run pytest` passes, and `grill.yaml` at 10 runs passes every gate for under $10 in `summary.md`. (R1, R2, R3, R4, R5, R6, R7, R8)

## Open questions and answers
- Q1: What counts as a pass? A: A restatement of all the answers before the scripted stop, not a count of question turns. (owner, D1)

Approval: Jayson De los Reyes, 2026-12-06T08:34:55Z, "The owner approved the requirements as written, including A1 (the neutral reply after an early restatement)."
