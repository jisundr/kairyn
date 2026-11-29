---
task: 2026-11-29-product-grill
stage: requirements
summary: "A shipped product grill skill for an idea with no repo, its product concept store, and a setup step that seeds backlog ideas from an approved concept."
---

# Requirements: A grill for a product idea without a repo

## Problem statement

With a product idea and no repo, kairyn cannot test the idea before work starts. `/kairyn:grill` needs `.kairyn/` and ends in a code task. Nothing carries a tested idea into a new kairyn repo. (D5)

## Scope
In: a shipped product grill skill, its product concept store and approval, a setup step, two evals. (D1-D3, D6-D10)
Out: changes to `/kairyn:grill`, `plugin/stages/GRILL.md` or `/kairyn:init`. (D1, D2)
Out: an eval that publishes a real Artifact. (D10)
Out: delete of a product concept, and triage of captured ideas. The user does both. (D6, BACKLOG.md)

## Requirements
- R1: The product grill shall run in any folder, with or without a git repo or `.kairyn/`. (D1, D3)
- R2: The product grill shall ask no question about a repo or its code. (D4)
- R3: The product grill shall ask in rounds of at most 3 numbered questions with recommended answers, then wait. (D10, A2)
- R4: The product grill shall ask about the user, the problem, why now, the current option, the worth-it signal, the kill reason and the smallest first version before it restates the concept. (request, D4)
- R5: When the user answers a round, the product grill shall write each answer to the product concept as one decision. (D10)
- R6: Where the Artifact tool is available, the product grill shall store the product concept as a private Artifact and print its link. (D6, D8)
- R7: Where the Artifact tool is not available, the product grill shall write the product concept to `~/Documents/kairyn/products/<slug>.md`, make the folder if it is missing, and print the full path. (D8)
- R8: If a file already exists at that path, the product grill shall not change it and shall ask the user for another slug. (D8)
- R9: When no topic is open or the user says stop, the product grill shall restate the concept in at most 5 sentences and ask the user to approve it. (D7)
- R10: When the user approves, the product grill shall write the approval line with the user's words to the product concept in the same store. (D9, A3)
- R11: If a reply does not approve, the product grill shall keep `Approval: pending`. (D7)
- R12: The product grill shall create no `docs/tasks/`, `STATE.md` or `.kairyn/`, and start no other stage. (D5)
- R13: When the user runs the setup step with an Artifact link or a file path, the setup step shall capture each part of the smallest first version as one inbox idea with `backlog.py capture`. (D2, D9)
- R14: If the product concept has no approval line, or has `Approval: pending`, the setup step shall capture nothing and tell the user why. (D7, D9)
- R15: When the user gives neither a link nor a path, the setup step shall list the approved files in `~/Documents/kairyn/products/` and ask which one to use. (D9)
- R16: If the folder has no `.kairyn/`, the setup step shall tell the user to run `git init` and `/kairyn:init`, and stop. (D2)
- R17: The setup step shall not change the product concept, and shall not triage the ideas it captures. (D9, BACKLOG.md)

## Non-functional needs
- Accessibility, performance: not applicable: no source states a need.
- Security: the Artifact is private. Outside a repo, it writes only in `~/Documents/kairyn/products/`. (D6, D8)
- Observability: not applicable: no source states a need.

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | The skill names are `/kairyn:product` (product grill) and `/kairyn:product-setup` (setup step). | Jayson De los Reyes |
| A2 | assumption | The product grill asks in rounds like the code grill (ADR 0027). | Jayson De los Reyes |
| A3 | assumption | With no git repo, `git config user.name` can be empty. Then the product grill asks for a name. | design |
| A4 | assumption | With no `.kairyn/`, the instructions come from the plugin. No repo can edit them. | design |
| A5 | assumption | The setup step proposes effort and impact for each idea. | design |
| K1 | risk | The Artifact tool needs a claude.ai sign-in. Users on an API key, Bedrock or Vertex get the file (guess). | Jayson De los Reyes |
| K2 | risk | No eval covers the Artifact path. Only real use finds a break. | Jayson De los Reyes |
| K3 | risk | A write to `~/Documents/` can need a permission prompt. | design |
| K4 | risk | A plugin change needs a version bump, release hashes and paid evals. | design |
| X1 | dependency | The Artifact tool; `backlog.py capture`; `/kairyn:init`. | Claude Code, kairyn |

## Acceptance criteria
- [ ] Eval 1, an empty folder with no git repo and no Artifact tool, runs the product grill to approval. (R1, R7)
- [ ] Eval 1 finds no repo or code question; rounds of 1 to 3 numbered questions with a recommendation, then a wait; all 7 topics before the restatement. (R2, R3, R4)
- [ ] Eval 1 finds each accepted answer as a decision in `~/Documents/kairyn/products/<slug>.md` of the eval's home folder, and that path in the reply. (R5, R7)
- [ ] Eval 1 finds a restatement of at most 5 sentences, `Approval: pending` before the approval, the user's words after it, and no `docs/tasks/`, `STATE.md` or `.kairyn/`. (R9, R10, R11, R12)
- [ ] A test with a file already at the path finds it unchanged and a request for another slug. (R8)
- [ ] The owner's real use gets a private Artifact link. (R6)
- [ ] Eval 2, in a kairyn repo, finds one inbox idea per part of the smallest first version from an approved file, and the file unchanged. (R13, R17)
- [ ] Eval 2 finds no idea and a reason for `Approval: pending`, the approved list with no argument, and the `git init` and `/kairyn:init` message with no `.kairyn/`. (R14, R15, R16)

## Open questions and answers
- None. The owner confirms A1, A2, K1 and K2 at approval.

Approval: pending
