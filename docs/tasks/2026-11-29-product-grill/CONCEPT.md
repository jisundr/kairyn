---
task: 2026-11-29-product-grill
stage: grill
summary: "Grill a product idea that has no repo yet, and end with a short product concept, not a code task."
---

# Concept: A grill for a product idea without a repo

## Concept
A new kairyn skill, the product grill, grills a product or project with no repo yet: commercial, internal or personal (D1, D3, D5, D16). It first asks the kind, then asks what is needed to decide and to build it, and no repo questions (D4, D15). A Sonnet research subagent finds cited, dated outside evidence; with no web access it marks those topics "not researched" (D12). Before the restatement, an Opus devil's-advocate subagent with a fresh context writes the case against the idea, and the grill asks the user about each serious point (D13). Each recommendation names its evidence or says "(guess)", and the restatement ends with a verdict of build, test first or drop, plus the case against (D14). The product concept is a private Artifact, else `~/Documents/kairyn/products/<slug>.md`; after approval, a setup step in a new kairyn repo turns its smallest first version into inbox ideas (D2, D6-D9).

## Decisions
- D1: The product grill is its own skill, separate from `/kairyn:grill`. (user)
- D2: The product concept is an input to set up a kairyn repo later, for example `/kairyn:init` and the first backlog ideas. (user)
- D3: The product grill is for any kairyn user. It ships in the plugin. (user accepted)
- D4: Proof: the owner grills one real product idea in a folder with no repo and acts on the product concept. An eval also checks it. The eval checks that it asks no repo questions. It checks that it covers the user, problem, why now, current option, worth-it signal, kill reason and smallest first version. (user accepted)
- D5: Problem: when a kairyn user has a product idea and no repo yet, kairyn cannot test the idea before work starts. `/kairyn:grill` needs a repo with `.kairyn/` and ends in a code task. After the idea is tested, nothing carries it into a new kairyn repo. (user accepted)
- D6: The user wants the product concept as a claude.ai Artifact, not a file in the folder. It is durable, and the user can delete it. Availability and fallback stay open (Q7). (user)
- D7: The product grill ends with a request to approve the product concept. Only an approved product concept seeds backlog ideas after `/kairyn:init`. (user)
- D8: Store: an Artifact when the tool is available. Else a file in a folder that the user can open in Finder: `~/Documents/kairyn/products/<slug>.md`. The skill prints the full path. The skill never overwrites a file. (user, at approval)
- D9: The approval line is in the product concept: `Approval: <name>, <timestamp>, "<words>"`. The setup step takes an Artifact link or a file path. With neither, it lists the approved files in `~/Documents/kairyn/products/`. It refuses a concept with `Approval: pending`. (user accepted)
- D10: Two eval scenarios, each in an empty folder with no repo and no Artifact tool. One checks the product grill: rounds, records answers, waits, approval gate, no repo questions, the 7 topics, and the file with its approval line. One checks that the setup step seeds ideas only from an approved concept. (user accepted)
- D11: The product grill also does research for outside evidence: who has the problem, what exists today, competitors and signs of demand. A devil's advocate argues against the idea and looks for what kills it. Recommendations follow the evidence, not the user's view. (user, at requirements review)
- D12: Research is a subagent shipped in the plugin, on Sonnet, with WebSearch and WebFetch only. It runs once when the user and the problem are clear, and again when the user asks. Each finding has its source link and date. The product concept keeps a Sources list. With no web access, it marks those topics "not researched", and the grill goes on. (user accepted)
- D13: The devil's advocate is a separate subagent on Opus with a fresh context. It reads only the draft product concept and the research findings. It runs once before the restatement. It returns the case against the idea and what kills it. The grill asks the user about each serious point. The product concept keeps a "Case against" section. (user accepted)
- D14: Unbiased means: each recommendation names its evidence (a source, the research or a user answer) or says "(guess)". No recommendation only repeats the user's view. The restatement ends with a verdict (build, test first or drop) and the case against. An eval gives a weak idea and stubbed research against it, and checks that the verdict is not build. (user accepted)
- D15: The interview gets what the user needs to make the product, not only to test it: core features and main flow, platform, constraints, first-release in and out, and a success metric. (user; reading to confirm)
- D16: A product is any product or project: commercial, internal tool or personal tool. Money is not assumed. Business model questions are for commercial only. Research and "worth it" follow the kind: revenue, time saved, pain removed or learning. (user)

## Terms
| Term | Meaning |
|---|---|
| product idea | An idea for a new product or project, commercial, internal or personal, that has no repo yet. |
| product concept | The short one-pager that the product grill writes. |
| product grill | The new skill that grills a product idea (D1). |
| Artifact | A private claude.ai page that Claude Code publishes, reads back by its link, and deletes. |
| setup step | The later step that seeds backlog ideas from an approved product concept (D9). |
| verdict | The last line of the restatement: build, test first or drop (D14). |
| code grill | The current `/kairyn:grill`: it reads a repo and ends in a code task. |

## Open branches
- Q13: Which sections does the product concept template have, in which order?
- Q14: Does the research subagent use Agent Reach?
- Q15: Do the names say product or project?

Approval: pending
