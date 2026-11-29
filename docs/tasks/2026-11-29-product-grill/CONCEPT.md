---
task: 2026-11-29-product-grill
stage: grill
summary: "Grill a product idea that has no repo yet, and end with a short product concept, not a code task."
---

# Concept: A grill for a product idea without a repo

## Concept
A new kairyn skill, the product grill, grills a product idea that has no repo yet, for any kairyn user (D1, D3, D5). It asks in rounds about the user, the problem, why now, the current option, the worth-it signal, the kill reason and the smallest first version, and it asks no repo questions (D4). It writes the product concept as a private Artifact when the tool is available, else to `~/Documents/kairyn/products/<slug>.md`, and never overwrites (D6, D8). It ends with a request to approve, and records the approval line in the product concept; after `git init` and `/kairyn:init`, a setup step reads an approved concept by its link or path and captures each part of the smallest first version as an inbox idea with `backlog.py capture` (D2, D7, D9). Two evals with no repo and no Artifact tool prove the grill and the setup gate, and the owner's real use proves the Artifact path (D4, D10).

## Decisions
- D1: The product grill is its own skill, separate from `/kairyn:grill`. (user)
- D2: The product concept is an input to set up a kairyn repo later, for example `/kairyn:init` and the first backlog ideas. (user)
- D3: The product grill is for any kairyn user. It ships in the plugin. (user accepted)
- D4: Proof: the owner grills one real product idea in a folder with no repo and acts on the product concept. An eval also checks it. The eval checks that it asks no repo questions. It checks that it covers the user, problem, why now, current option, worth-it signal, kill reason and smallest first version. (user accepted)
- D5: Problem: when a kairyn user has a product idea and no repo yet, kairyn cannot test the idea before work starts. `/kairyn:grill` needs a repo with `.kairyn/` and ends in a code task. After the idea is tested, nothing carries it into a new kairyn repo. (user accepted)
- D6: The user wants the product concept as a claude.ai Artifact, not a file in the folder. It is durable, and the user can delete it. Availability and fallback stay open (Q7). (user)
- D7: The product grill ends with a request to approve the product concept. Only an approved product concept seeds backlog ideas after `/kairyn:init`. (user)
- D8: Store: an Artifact when the tool is available. Else a file in a folder that the user can open in Finder: `~/Documents/kairyn/products/<slug>.md`. The skill prints the full path. The skill never overwrites a file. (user, at approval)
- D9: The approval line is in the product concept: `Approval: <name>, <timestamp>, "<words>"`. The setup step takes an Artifact link or a file path. With neither, it lists the approved files in `~/Documents/kairyn/products/`. It refuses a concept with `Approval: Jayson De los Reyes, 2026-11-29T05:51:07Z, "Approved, use ~/Documents/kairyn/products"`. (user accepted)
- D10: Two eval scenarios, each in an empty folder with no repo and no Artifact tool. One checks the product grill: rounds, records answers, waits, approval gate, no repo questions, the 7 topics, and the file with its approval line. One checks that the setup step seeds ideas only from an approved concept. (user accepted)

## Terms
| Term | Meaning |
|---|---|
| product idea | An idea for a new product or project that has no repo yet. |
| product concept | The short one-pager that the product grill writes. |
| product grill | The new skill that grills a product idea (D1). |
| Artifact | A private claude.ai page that Claude Code publishes, reads back by its link, and deletes. |
| setup step | The later step that seeds backlog ideas from an approved product concept (D9). |
| code grill | The current `/kairyn:grill`: it reads a repo and ends in a code task. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-11-29T05:51:07Z, "Approved, use ~/Documents/kairyn/products"
