---
title: "A dispatched worker stops cleanly at the approval gate"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-21
effort: medium
impact: medium
review_by:
---

# A dispatched worker stops cleanly at the approval gate

**Raw request:** Found when kairyn ran inside a dispatched worker (a coordinator bot started the worker; the owner answers through that bot): the worker asked for requirements approval, the answer came later through the coordinating bot, and the worker had to record the gap in REQUIREMENTS.md and continue before approval arrived. (reported by an agent, via the coordinator, 2026-12-21)

**Problem (AI draft):** The requirements stage assumes the owner answers in the same session. A dispatched worker's question goes out through a coordinator and the answer comes back later, maybe after the worker's turn ends, so the worker either waits with no supported way to stop or goes on unapproved and writes the gap down by hand. Proposal: when the owner is not in the session, the stage records Approval: pending with who was asked and how, sets a needs-approval stop in STATE.md, and ends the turn; the approval line is written when the answer arrives, and the stage resumes from there. Needs evals for the stage text. Related: production-line-file (runner exit states such as needs-approval) and afk-gates-without-afk-run.

# Log

2026-12-21T02:06:18Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
2026-12-23T05:49:08Z [note] Source corrected: reported by an agent, not the owner. Effort and impact are AI proposals.
