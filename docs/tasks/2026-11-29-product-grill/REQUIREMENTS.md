---
task: 2026-11-29-product-grill
stage: requirements
summary: "A shipped product grill for an idea with no repo: research, a devil's advocate, unbiased verdicts, a concept store, and a setup step for backlog ideas."
---

# Requirements: A grill for a product idea without a repo

## Problem statement

With a product idea and no repo, kairyn cannot test the idea before work starts. `/kairyn:grill` needs `.kairyn/` and ends in a code task. Nothing carries a tested idea into a new kairyn repo. (D5)

## Scope
In: the product grill skill, a research and a devil's-advocate subagent, the product concept store and approval, a setup step, two evals. (D1-D3, D6-D14)
Out: changes to `/kairyn:grill`, `GRILL.md` or `/kairyn:init`; an eval with a real Artifact or live web; delete of a concept and triage of ideas, which the user does. (D1, D2, D6, D10)

## Requirements
- R1: The product grill shall run in any folder, with or without git or `.kairyn/`, and ask no question about a repo or code. (D1, D3, D4)
- R2: The product grill shall ask in rounds of at most 3 numbered questions with recommended answers, then wait. (D10, A2)
- R3: The product grill shall ask about the user, the problem, why now, the current option, the worth-it signal, the kill reason and the smallest first version before it restates. (request, D4)
- R4: When the user answers, the product grill shall write each answer to the product concept as one decision. (D10)
- R5: When the user and the problem are clear, or the user asks, the product grill shall run the research subagent. (D12)
- R6: The research subagent shall use only WebSearch and WebFetch, and give each finding its source link and date. (D12)
- R7: If no web access is available, the product grill shall mark the research topics "not researched" and go on. (D12)
- R8: Before the restatement, the product grill shall run the devil's-advocate subagent, on Opus with a fresh context, with only the draft concept and the findings. (D13)
- R9: When the devil's advocate returns, the product grill shall ask the user about each serious point and keep a "Case against" section. (D13)
- R10: The product grill shall name the evidence of each recommendation, or mark it "(guess)", and give no recommendation that only repeats the user's view. (D14)
- R11: When no topic is open or the user says stop, the product grill shall restate the concept in at most 5 sentences, end with a verdict of build, test first or drop and the case against, and ask for approval. (D7, D14)
- R12: When the user approves, the product grill shall write the approval line with the user's words; else it shall keep `Approval: pending`. (D7, D9, A3)
- R13: Where the Artifact tool is available, the product grill shall store the concept as a private Artifact and print its link. (D6, D8)
- R14: Where it is not, the product grill shall write `~/Documents/kairyn/products/<slug>.md`, never overwrite a file, and print the path. (D8)
- R15: The product grill shall create no `docs/tasks/`, `STATE.md` or `.kairyn/`, and start no other stage. (D5)
- R16: When given an Artifact link or a file path, the setup step shall capture each part of the smallest first version as one inbox idea with `backlog.py capture`. (D2, D9)
- R17: If the concept is not approved, the setup step shall capture nothing and say why. (D7, D9)
- R18: With no argument, the setup step shall list the approved files in `~/Documents/kairyn/products/`; with no `.kairyn/`, it shall tell the user to run `git init` and `/kairyn:init`, and stop. (D2, D9)
- R19: The setup step shall not change the concept or triage the ideas. (D9, BACKLOG.md)

## Non-functional needs
- Accessibility, performance, observability: not applicable: no source states a need.
- Security: the Artifact is private. Outside a repo, it writes only in `~/Documents/kairyn/products/`. The research subagent has only web tools. (D6, D8, D12)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | Names: `/kairyn:product` and `/kairyn:product-setup`. | Jayson De los Reyes |
| A2 | assumption | Rounds work like the code grill (ADR 0027). | Jayson De los Reyes |
| A3 | assumption | With no git repo, the product grill asks for the approver's name. | design |
| A4 | assumption | With no `.kairyn/`, instructions come from the plugin, not a repo. | design |
| K1 | risk | No claude.ai sign-in or no web search (guess): file store, "not researched". | Jayson De los Reyes |
| K2 | risk | No eval covers the Artifact path or live web. | Jayson De los Reyes |
| K3 | risk | The Opus subagent and web research add cost per grill. | design |
| K4 | risk | Plugin agents need a new budget line, a version bump and paid evals. | design |
| X1 | dependency | Artifact, WebSearch, WebFetch; `backlog.py capture`; `/kairyn:init`. | Claude Code, kairyn |

## Acceptance criteria
- [ ] Eval 1, an empty folder with no Artifact tool and stubbed research, runs the grill to approval with no repo question, rounds of 1 to 3, all 7 topics. (R1, R2, R3)
- [ ] Eval 1 finds each answer and each cited finding in `~/Documents/kairyn/products/<slug>.md`, and no `docs/tasks/` or `.kairyn/`. (R4, R5, R6, R14, R15)
- [ ] Eval 1, with a weak idea and contrary findings, finds a "Case against", evidence or "(guess)" per recommendation, and a verdict that is not build. (R8, R9, R10, R11)
- [ ] Eval 1 finds `Approval: pending` before approval and the user's words after it. (R12)
- [ ] An eval run with web tools denied finds "not researched". (R7)
- [ ] A test finds an existing file unchanged. The owner's real use gets an Artifact link. (R13, R14)
- [ ] Eval 2 finds one inbox idea per first-version part from an approved file, the file unchanged, no idea for a pending one, the list with no argument, and the init message with no `.kairyn/`. (R16-R19)

## Open questions and answers
- None. The owner confirms A1, A2, K1 and K2 at approval.

Approval: pending
