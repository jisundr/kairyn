---
title: "Product grill hardening: evidence labels, eval PATH, the three kinds"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-11-29
effort: medium
impact: medium
review_by:
---

# Product grill hardening: evidence labels, eval PATH, the three kinds

**Raw request:** Capture one follow-up backlog idea: 'product grill hardening'. (owner, via the coordinator, PR #85)

**Problem (AI draft):** The /kairyn:product evals fail the owner's evidence rule: evidence 3/10 (product) and 2/10 (product_weak), kind_first 7/10, in run 20261129T112659Z (earlier smokes: 20261129T*-smoke5 to smoke10). The grill writes honest 'nothing known' lines without (guess) or (not researched), and round 1 sometimes names the kind without all of commercial, internal and personal. Fixes to weigh: a script check for evidence labels ((guess), (my proposal), (not researched)), as product.py check does for research; an eval PATH without the user's real agent-reach (the product_no_research runs used ~/.local/bin/agent-reach and hit its rate limit); and the three kinds restored in the stage's first question, which needs a cut in the 500-token stage.

# Log

2026-11-29T12:02:17Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
2026-11-29T23:41:04Z [triage] Kept: the product evals fail the evidence rule (3/10, 2/10, kind_first 7/10); needs evals. Status triaged. Effort medium, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
