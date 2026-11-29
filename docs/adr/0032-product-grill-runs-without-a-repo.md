# 32. The product grill runs without a repo and keeps its concept outside one

Date: 2026-11-29

## Status
Accepted

## Context
Task 2026-11-29-product-grill. `/kairyn:grill` needs `.kairyn/` and ends in a code task. The owner wanted to test a product idea (commercial, internal tool or personal tool) before any repo exists, and to carry it into a new kairyn repo later (D1, D2, D5, D16).

## Decision
- `/kairyn:product` is its own skill, not a mode of the code grill (D1). It reads `PRODUCT.md` from the plugin, because a folder with no repo has no `.kairyn/stages/`. It creates no `docs/tasks/`, `STATE.md` or `.kairyn/` (R15).
- The concept is always `~/Documents/kairyn/products/<slug>.md`. It is also published as a private Artifact when the tool is available, because the Artifact needs a local file and the research check is a script (D8, D24).
- `plugin/scripts/product.py` makes each write that must always work: `new` never overwrites, `check` refuses a Verdict until each research topic of the kind has a linked, dated finding (D23), `approve` writes the approval line, and `ideas` serves only an approved concept in a folder with `.kairyn/`.
- Research is required. It tries WebSearch and WebFetch, then `agent-reach`, then Chrome. It installs a pinned `agent-reach` (v1.6.1) only after a yes, and never logs in (D20-D22).
- `/kairyn:product-setup` turns an approved concept's First version "In" lines into inbox ideas with `backlog.py capture` (D9).

## Consequences
- No repo can edit the product stage, since it ships only in the plugin.
- Writes to `~/Documents/` can ask for permission in a real session.
- The eval cannot cover a real Artifact or live web; the owner's real use covers the Artifact path.
