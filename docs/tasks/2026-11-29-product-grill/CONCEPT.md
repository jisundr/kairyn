---
task: 2026-11-29-product-grill
stage: grill
summary: "Grill a product idea that has no repo yet, and end with a short product concept, not a code task."
---

# Concept: A grill for a product idea without a repo

## Concept
Not confirmed yet.

## Decisions
- D1: The product grill is its own skill, separate from `/kairyn:grill`. (user)
- D2: The product concept is an input to set up a kairyn repo later, for example `/kairyn:init` and the first backlog ideas. (user)
- D3: The product grill is for any kairyn user. It ships in the plugin. (user accepted)
- D4: Proof: the owner grills one real product idea in a folder with no repo and acts on the product concept. An eval also checks it. The eval checks that it asks no repo questions. It checks that it covers the user, problem, why now, current option, worth-it signal, kill reason and smallest first version. (user accepted)
- D5: Problem: when a kairyn user has a product idea and no repo yet, kairyn cannot test the idea before work starts. `/kairyn:grill` needs a repo with `.kairyn/` and ends in a code task. After the idea is tested, nothing carries it into a new kairyn repo. (user accepted)
- D6: The user wants the product concept as a claude.ai Artifact, not a file in the folder. It is durable, and the user can delete it. Availability and fallback stay open (Q7). (user)
- D7: The product grill ends with a request to approve the product concept. Only an approved product concept seeds backlog ideas after `/kairyn:init`. (user)

## Terms
| Term | Meaning |
|---|---|
| product idea | An idea for a new product or project that has no repo yet. |
| product concept | The short one-pager that the product grill writes. |
| product grill | The new skill that grills a product idea (D1). |
| Artifact | A private claude.ai page that Claude Code publishes, reads back by its link, and deletes. |
| code grill | The current `/kairyn:grill`: it reads a repo and ends in a code task. |

## Open branches
- Q7: Which store holds the product concept when the Artifact tool is not available?
- Q8: Where is the approval recorded, with no repo and no `STATE.md`?
- Q9: Which eval proves it, when an eval cannot publish a real Artifact?

Approval: pending
