---
task: 2026-11-29-product-grill
stage: grill
summary: "Grill a product idea that has no repo yet, and end with a short product concept, not a code task."
---

# Concept: A grill for a product idea without a repo

## Concept
Not confirmed yet. Reopened: research is required and cannot be skipped (D20).

## Decisions
- D1: The product grill is its own skill, separate from `/kairyn:grill`. (user)
- D2: The product concept is an input to set up a kairyn repo later: `/kairyn:init` and the first backlog ideas. (user)
- D3: It is for any kairyn user and ships in the plugin. (user accepted)
- D4: Proof: the owner's real use in a folder with no repo, and an eval. (user accepted)
- D5: Problem: with a product idea and no repo, kairyn cannot test the idea before work starts. `/kairyn:grill` needs `.kairyn/` and ends in a code task. Nothing carries a tested idea into a new kairyn repo. (user accepted)
- D6: The product concept is a private claude.ai Artifact. It is durable, and the user can delete it. (user)
- D7: The grill ends with a request to approve. Only an approved concept seeds backlog ideas after `/kairyn:init`. (user)
- D8: With no Artifact tool, the store is `~/Documents/kairyn/products/<slug>.md`. The skill prints the path and never overwrites a file. (user, at approval)
- D9: The approval line is in the concept: `Approval: <name>, <timestamp>, "<words>"`. The setup step takes a link or a path; with neither, it lists the approved files. It refuses `Approval: pending`. (user accepted)
- D10: Two evals in an empty folder with no repo and no Artifact tool: one for the grill, one for the setup step. (user accepted)
- D11: The grill also does research, has a devil's advocate, and its recommendations follow the evidence. (user)
- D12: Research is a Sonnet subagent shipped in the plugin. It runs when the user and the problem are clear, and when the user asks. Each finding has its link and date. Its "not researched" fallback is replaced by D20. (user accepted)
- D13: The devil's advocate is an Opus subagent with a fresh context. It reads only the draft concept and the findings, before the restatement. The grill asks the user about each serious point and keeps a "Case against" section. (user accepted)
- D14: Unbiased: each recommendation names its evidence or says "(guess)". None only repeats the user's view. The restatement ends with a verdict (build, test first or drop) and the case against. An eval with a weak idea and contrary findings checks that the verdict is not build. (user accepted)
- D15: The interview also gets what is needed to make the product: features and main flow, platform, constraints, first version in and out, success metric. (user)
- D16: A product is commercial, an internal tool or a personal tool. The grill asks the kind first. Business model questions are for commercial only. Worth it is revenue, time saved, pain removed or learning. (user)
- D17: When `agent-reach` is installed, research also uses its search and read actions, never its login, update or uninstall commands. (user accepted)
- D18: Template `templates/PRODUCT.md`: front matter (slug, kind, summary); Concept; Who it is for; Problem; What they use today; Why now; Worth it; Core features and main flow; Platform; Constraints; Business model; Research findings; Case against; First version (In, Out, Success); Decisions; Verdict; Approval. Rounds go in that order. (user accepted)
- D19: The names say "product": `/kairyn:product`, `/kairyn:product-setup`. (user accepted)
- D20: Research is required. The grill cannot restate or give a verdict without it. It tries every way it has: WebSearch and WebFetch, `agent-reach`, and the Chrome browser. If `agent-reach` is missing, it offers to install it, only after the user says yes. It never logs in to a site for the user; it names the sites that need a login. (user)

## Terms
| Term | Meaning |
|---|---|
| product | Anything the user makes: commercial, internal or personal (D16). |
| product concept | The one-pager that the product grill writes. |
| setup step | The step that seeds backlog ideas from an approved concept (D9). |
| verdict | build, test first or drop (D14). |
| code grill | `/kairyn:grill`: it reads a repo and ends in a code task. |

## Open branches
- Q16: In which order does research try its tools, and what happens when none works?
- Q17: How does the grill offer to install `agent-reach`?
- Q18: What counts as research done, and how does an eval check that it cannot be skipped?

Approval: pending
