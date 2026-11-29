---
task: 2026-11-29-product-grill
stage: requirements
summary: "A shipped product grill for an idea with no repo: research, a devil's advocate, unbiased verdicts, a concept store, and a setup step for backlog ideas."
---

# Requirements: A grill for a product idea without a repo

## Problem statement

With a product idea and no repo, kairyn cannot test the idea before work starts. `/kairyn:grill` needs `.kairyn/` and ends in a code task. Nothing carries a tested idea into a new kairyn repo. (D5)

## Scope
In: the product grill, its research and devil's-advocate subagents, template, store, approval, setup step and two evals. (D1-D3, D6-D16)
Out: changes to `/kairyn:grill`, `GRILL.md` or `/kairyn:init`; an eval with a real Artifact or live web; delete of a concept and triage of ideas, which the user does. (D1, D2, D6, D10)

## Requirements
- R1: The product grill shall run in any folder, with or without git or `.kairyn/`, and ask no question about a repo or code. (D1, D3, D4)
- R2: The product grill shall ask in rounds of at most 3 numbered questions with recommended answers, then wait. (D10, A2)
- R3: The product grill shall first ask the kind (commercial, internal or personal), then ask for each template section by priority, and ask business model questions only for a commercial kind. (request, D4, D15, D16)
- R4: When the user answers, the product grill shall write each answer to the product concept as one decision. (D10)
- R5: When the user and the problem are clear, or the user asks, the product grill shall run the research subagent. (D12)
- R6: The research subagent shall use only WebSearch, WebFetch and, when installed, the search and read actions of `agent-reach`, and give each finding its link and date. (D12, Q14)
- R7: If no web access is available, the product grill shall mark the research topics "not researched" and go on. (D12)
- R8: Before the restatement, the product grill shall run the devil's-advocate subagent, on Opus with a fresh context, with only the draft concept and the findings. (D13)
- R9: When the devil's advocate returns, the product grill shall ask the user about each serious point and keep a "Case against" section. (D13)
- R10: The product grill shall name the evidence of each recommendation or mark it "(guess)", repeat no view only because the user holds it, and judge worth it by the kind, not only by revenue. (D14, D16)
- R11: When no topic is open or the user says stop, the product grill shall restate the concept in at most 5 sentences, end with a verdict of build, test first or drop and the case against, and ask for approval. (D7, D14)
- R12: When the user approves, the product grill shall write the approval line with the user's words; else it shall keep `Approval: pending`. (D7, D9, A3)
- R13: Where the Artifact tool is available, the product grill shall store the concept as a private Artifact; else in `~/Documents/kairyn/products/<slug>.md`, never overwriting a file. It shall print the link or path. (D6, D8)
- R14: The product grill shall fill the shipped template `templates/PRODUCT.md`, read from the plugin. (Q13)
- R15: The product grill shall create no `docs/tasks/`, `STATE.md` or `.kairyn/`, and start no other stage. (D5)
- R16: When given an Artifact link or a file path, the setup step shall capture each part of the smallest first version as one inbox idea with `backlog.py capture`. (D2, D9)
- R17: If the concept is not approved, the setup step shall capture nothing and say why. (D7, D9)
- R18: With no argument, the setup step shall list the approved files in `~/Documents/kairyn/products/`; with no `.kairyn/`, it shall tell the user to run `git init` and `/kairyn:init`, and stop. (D2, D9)
- R19: The setup step shall not change the concept or triage the ideas. (D9, BACKLOG.md)

## Non-functional needs
- Security: the Artifact is private. Outside a repo, it writes only in `~/Documents/kairyn/products/`. Research only reads. (D6, D8, D12)
- Others: not applicable: no source states a need.

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | Names: `/kairyn:product` and `/kairyn:product-setup`. | Jayson De los Reyes |
| A2 | assumption | Rounds work like the code grill (ADR 0027). | Jayson De los Reyes |
| A3 | assumption | With no git repo, the product grill asks for the approver's name. | design |
| K1 | risk | No claude.ai sign-in, web search or `agent-reach` (guess): file store, "not researched". `agent-reach` channels can need the user's login. | Jayson De los Reyes |
| K2 | risk | No eval covers the Artifact path or live web. | Jayson De los Reyes |
| K3 | risk | The Opus subagent and research add cost. | design |
| K4 | risk | Plugin agents need a new budget line, a version bump and paid evals. | design |
| X1 | dependency | Artifact, WebSearch, WebFetch, optional `agent-reach` (MIT). | Claude Code, user |

## Acceptance criteria
- [ ] Eval 1, an empty folder with no Artifact tool and stubbed research and `agent-reach`, runs an internal-tool grill to approval: kind first, no repo or business model question, rounds of 1 to 3. (R1, R2, R3, R6)
- [ ] Eval 1 finds each answer and cited finding in the file, and no `docs/tasks/` or `.kairyn/`. (R4, R5, R15)
- [ ] Eval 1, with a weak idea and contrary findings, finds a "Case against", evidence or "(guess)" per recommendation, and a verdict that is not build. (R8, R9, R10, R11)
- [ ] Eval 1 finds `Approval: pending` before approval and the user's words after it. (R12)
- [ ] An eval run with web tools denied finds "not researched". (R7)
- [ ] A test finds an existing file unchanged; the owner's real use gets an Artifact link; eval 1 finds each template section. (R13, R14)
- [ ] Eval 2 finds one inbox idea per first-version part from an approved file, the file unchanged, no idea for a pending one, the list with no argument, and the init message with no `.kairyn/`. (R16-R19)

## Open questions and answers
- None. The owner confirms A1, A2, K1, K2.

Approval: pending
