---
title: "A line file describes each product's production line, with kairyn stages as default steps"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-10
effort: high
impact: high
review_by:
---

# A line file describes each product's production line, with kairyn stages as default steps

**Raw request:** Kairyn becomes the software factory builder: in development you build the production line alongside the product. One file per product describes its line: ordered steps, the gates for each step, owner approval checkpoints, and what runs each step (person, Claude, CI, Orca workers). Kairyn's stages become a default set of steps a line picks from; products add their own. Retro proposes line changes. Kairyn has no scheduler. Kairyn could go first by writing down its own line.

**Problem (AI draft):** Not yet grilled. Kairyn's stages are a fixed sequence, so a product cannot say which steps it runs, what gates each one, where the owner approves, or who runs it (person, Claude, CI, Orca workers). Proposal: one line file per product (under `.kairyn/`, name set in the grill) listing ordered steps with gates, approval checkpoints and runner. Kairyn's stages (requirements, design, build, review, close, ...) become default steps; a product adds its own. Retro proposes line changes; the owner approves them like any change. Kairyn has no scheduler: the line says what runs, outside runners (Orca, CI, Claude Code sessions) decide when. Kairyn writes down its own line first. Risks: two sources of truth (fixed stages vs line file) and migrating repos without breaking `/kairyn:upgrade`; runners need machine-readable task state and exit states (needs-approval, blocked, ready-to-merge); model-judged gates are flaky and evals cost at volume, so prefer script checks. [line-setup](20261210004359-line-setup.md) builds on this.

**KB sync 2026-12-19:** anything meant for reuse is a template: defaults in config, an assumptions doc, a shipped eval, and a second person can install it from the docs alone.

# Log

2026-12-10T00:43:53Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort high, impact high proposed by the AI.
2026-12-10T01:24:28Z [triage] Kept: Direction change; owner grills first. Status triaged. Effort high, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
