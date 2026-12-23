---
title: "Init finishes first-run setup"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-20
effort: low
impact: high
review_by:
---

# Init finishes first-run setup

**Raw request:** /kairyn:init (kairyn 0.26.6) on a fresh repo leaves it half set up: (1) init never asks what the project is, so the generated CLAUDE.md has no project description; (2) docs/tasks/ is created empty with no .gitkeep, so git does not track it; (3) afk.yml gates are all empty, so /kairyn:build cannot run until a test command is set, and init gives no prompt or warning; (4) the README says to add marketplace jisundr/kairyn, but where a local folder marketplace (a kairyn checkout) is already named kairyn, the two names clash (reported by an agent, via the coordinator, 2026-12-20)

**Problem (AI draft):** The first run is the worst moment to leave gaps: a new user ends init with a CLAUDE.md that does not say what the project is, an untracked docs/tasks/, and a /kairyn:build that fails on empty gates with no earlier warning. Proposal, one idea with four parts: init asks for a one-line project description and writes it to CLAUDE.md; init adds docs/tasks/.gitkeep; init asks for or detects a test command for afk.yml gates, or warns that build needs one; the README covers the marketplace name clash with a local kairyn checkout.

# Log

2026-12-20T06:09:26Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact high proposed by the AI.
2026-12-23T05:49:08Z [note] Source corrected: reported by an agent, not the owner. Effort and impact are AI proposals.
