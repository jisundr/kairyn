---
title: "Run the built-in review gates without afk.py run"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-21
effort: low
impact: high
review_by:
---

# Run the built-in review gates without afk.py run

**Raw request:** Found when kairyn ran inside a dispatched worker: afk.py could not run that task, so the design, commits and sessions gates never ran; the worker recorded that by hand in GATES.md. (reported by an agent, via the coordinator, 2026-12-21)

**Problem (AI draft):** The built-in review gates (design, commits, sessions) run only inside afk.py run. A task that afk.py cannot run, for example one built in a dispatched worker's own session, gets none of them, and GATES.md is written by hand with no exit codes. Proposal: a script entry point (for example afk.py gates <task>) that runs the built-in gates and the afk.yml gates on the task's commits after the base and writes GATES.md rows, with no claude sessions. Script tests only. Related: worker-approval-stop.

# Log

2026-12-21T02:06:18Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact high proposed by the AI.
2026-12-23T05:49:08Z [note] Source corrected: reported by an agent, not the owner. Effort and impact are AI proposals.
