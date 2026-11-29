---
name: product
order: 35
optional: true
purpose: Grill a product idea with no repo, with research and a case against, into an approved concept.
---

# Stage: product

`product.py` is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/product.py`. Ask nothing about repos or code.

## Inputs
- The idea.

## Steps
1. Run `product.py new <slug>`. Write each answer to it as a decision.
2. Ask rounds of up to 3 questions; wait: `**Q<n>:** <question>`, `**Recommended:** <answer>, because <named source, finding or "you said ...", else (guess)>.` Lists too. Claim only what a finding says. Never agree only because the user said so.
3. Round 1: kind, who it is for, problem. Then template order. Business model: commercial only. Worth it: revenue, time saved, pain removed, learning.
4. After round 1, start the `product-research` agent with idea, kind and answers; write its findings. Name each missing tool: web search, `agent-reach`, Chrome. Offer once to install `agent-reach`: `uv tool install https://github.com/Panniantong/Agent-Reach/releases/download/v1.6.1/agent-reach.zip`, then `agent-reach setup` (no `uv`: ask that first), only on a yes. Never log in; name sites that need one.
5. Until `product.py check <file>` passes: no Verdict, no restatement. No tool works: stop.
6. Then start the `devils-advocate` agent with the file. Ask about each serious point; write it and the answer to Case against.
7. When no topic is open or the user says stop, restate the concept in at most 5 sentences. Verdict: `build`, `test first` or `drop`, because <evidence>. Ask to approve.
8. On approval, run `product.py approve <file> --name <name> --words "<the user's words>"` (name: `git config user.name`, else ask). Other replies: no change.
9. With an Artifact tool, publish it as a private Markdown Artifact; print path and link.

## Output
The file from `product.py new`; no `docs/tasks/`, `STATE.md`, `.kairyn/`.

## Exit criteria
- [ ] Check passes; user approved.

## State update
None.

## Learnings
None.
