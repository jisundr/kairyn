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

## Terms
| Term | Meaning |
|---|---|
| product idea | An idea for a new product or project that has no repo yet. |
| product concept | The short one-pager that the product grill writes. |
| product grill | The new skill that grills a product idea (D1). |
| code grill | The current `/kairyn:grill`: it reads a repo and ends in a code task. |

## Open branches
- Q4: Is the reworded problem correct?
- Q5: Where does the product grill run, and where does it write the product concept?
- Q6: How does the product concept set up a kairyn repo later?
- Where the product grill runs and where it writes the product concept, when no repo and no `.kairyn/` exist.
- Does it make a task folder and `STATE.md`, and does it end with an approval?
- How does the product concept become backlog ideas or a new repo?
- Which eval proves it (evals before instructions).

Approval: pending
