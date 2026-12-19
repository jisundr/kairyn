---
title: "AFK run stops on a repeated call or a pass with no change"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-11
effort: low
impact: high
review_by:
---

# AFK run stops on a repeated call or a pass with no change

**Raw request:** From the knowledge-base sync of 2026-12-11 (KB d8c6269..4081a48), owner chose to capture

**Problem (AI draft):** afk.py stops only at its cost and minute limits, so a run that repeats the same tool call or makes no progress burns money and time until a cap. Proposal: stop the run when the same tool call comes 3 times, or after N passes with no file or test change, and write the call and its last output to STATE.md; a person decides whether the task, spec or tool is at fault, and the run is not restarted with a higher cap. Source: `03 Playbooks/Agents/04 Running an Agent Loop.md`, Escalation (the loop stops on a repeat).

# Log

2026-12-11T01:47:04Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact high proposed by the AI.
2026-12-18T23:58:08Z [triage] Kept: afk.py script stop that caps wasted spend, joins the AFK safety batch. Status triaged. Effort low, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
