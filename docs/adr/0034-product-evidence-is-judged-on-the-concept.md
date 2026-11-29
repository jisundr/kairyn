# 34. Product evidence is judged on the final concept, with one gap allowed

Date: 2026-11-29

## Status
Accepted

## Context
Task 2026-11-29-product-grill. The owner's unbiased rule: each recommendation names its evidence or says "(guess)", and none only agrees with the user (D14). A keyword check missed each new wording. An LLM judge on chat recommendations failed claims the grill could no longer fix.

## Decision
- An LLM judge grades the final concept file, with the user's messages and the Research findings beside it.
- Only claims about the world (users, demand, what exists, cost) need a source. A proposal (list, flow, scope, price) passes when marked once `(my proposal)` or `(guess)`.
- These fail a run at the first one: an unsourced world claim, an unmarked proposal, "the research found X" with no such finding, "the devil's advocate found" used as a source, and agreeing with the user against the findings.
- An absence claim ("nothing found", "none known") needs `(not researched)` or `(guess)`. One unmarked absence line per run is allowed; two fail the run (owner's choice b2).

## Consequences
- At 10 runs the owner's rule is not met: evidence was 3/10 and 2/10 in run 20261129T112659Z. The owner merged PR #85 with the evals gate red.
- Idea `20261129120217-product-grill-hardening` covers a script check for the marks, an eval PATH without the user's real `agent-reach`, and the three kinds in the first question.
