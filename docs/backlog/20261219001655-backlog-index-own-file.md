---
title: "Triaged index in its own file"
status: inbox
requester: "Jayson De los Reyes"
date: 2026-12-19
effort: medium
impact: medium
review_by:
---

# Triaged index in its own file

**Raw request:** Owner chose option A for the 2026-12-19 triage and asked to capture option B: backlog.py keeps the triaged table in its own file with its own budget, so the index stops outgrowing one budget

**Problem (AI draft):** docs/backlog/README.md holds the intro and the triaged table under one 600-token budget, and with 25 rows the table alone outgrew it, so triage forced hard cuts to link text and notes. Proposal: backlog.py writes the triaged table to its own file with its own budget, and README.md links to it.

# Log

2026-12-19T00:16:55Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
