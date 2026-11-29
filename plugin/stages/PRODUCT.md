---
name: product
order: 35
optional: true
purpose: Grill a product idea with no repo, with research and a case against, into an approved concept.
---

# Stage: product

`product.py` is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/product.py`. Ask nothing about a repo or code.

## Inputs
- The idea: commercial, internal tool or personal tool.

## Steps
1. Run `product.py new <slug>`. Write each answer in it as a decision.
2. Ask rounds of up to 3 questions, then wait: `**Q<n>:** <question>`, `**Recommended:** <answer>, because <evidence or (guess)>.` Never agree only because the user said it.
3. Round 1: the kind, who it is for, the problem. Then template order. Business model: commercial only. Worth it: revenue, time saved, pain removed or learning.
4. After round 1, start the `product-research` agent with the idea, kind and answers; write its findings. Name each missing tool: web search, `agent-reach`, Chrome extension. Offer once to install `agent-reach`: `uv tool install https://github.com/Panniantong/Agent-Reach/releases/download/v1.6.1/agent-reach.zip`, then `agent-reach setup`. No `uv`: ask that first. Install only on a yes. Never log in; name sites that need one.
5. Until `product.py check <file>` passes, no Verdict and no restatement. No tool works: stop.
6. Then start the `devils-advocate` agent with the file path. Ask about each serious point; write it and the answer in Case against.
7. Restate the concept in at most 5 sentences. Verdict: `build`, `test first` or `drop`, because <evidence>. Ask to approve.
8. On approval, run `product.py approve <file> --name <name> --words "<the user's words>"` (name: `git config user.name`, else ask). Other replies: no change.
9. With an Artifact tool, publish the file as a private Markdown Artifact; print path and link.

## Output
The file from `product.py new`. No `docs/tasks/`, `STATE.md` or `.kairyn/`.

## Exit criteria
- [ ] The check passes; the user approved.

## State update
None.

## Learnings
None.
