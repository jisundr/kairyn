---
title: "Fix-round commits skip the approval stop"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-07
effort: low
impact: high
review_by:
---

# Fix-round commits skip the approval stop

**Raw request:** Capture a backlog idea: fix-round commits skip the approval stop (owner chose to capture it, 2026-12-07, after the executable-config gate review, PR #105)

**Problem (AI draft):** The afk.py backstop maps each build commit to a slice by its T<n>. A commit with no T<n> (for example a fix-round commit) passes the backstop whenever any slice already has an approval. So after the owner approves one slice, a fix commit can edit a path on the approval list (afk.yml approval: or the built-in list: .claude settings or hooks, .github/workflows, .githooks, .husky, Makefile, package.json) with no stop. Proposal: a commit with no T<n> that touches an approval path always stops for its own approval. Script tests only. Found by the PR #105 self-review; pre-existing, not caused by #105.

# Log

2026-12-07T00:38:34Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-10T01:24:27Z [triage] Kept: After one slice approval a fix commit can change workflows or hooks with no stop. AFK safety batch. Status triaged. Effort low, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
