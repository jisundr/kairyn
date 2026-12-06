---
title: "Bring the model-routing stage up to its playbook"
status: inbox
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: medium
impact: medium
review_by:
---

# Bring the model-routing stage up to its playbook

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** MODEL-ROUTING.md lists stages 0 to 7. It has no effort per route, no model-retirement check, no batch path for traffic nobody waits on, and no fresh-context rerun of failing cases before a tier-up. Proposal: add these within the stage's token budget (cut or split). Needs model-routing evals. Source: `03 Playbooks/Inference/01 Adding Model Routing.md`.

# Log

2026-12-06T08:28:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
