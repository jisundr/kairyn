---
title: "Offer to turn a recorded agent mistake into a regression eval"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: medium
impact: medium
review_by: 2027-03-10
---

# Offer to turn a recorded agent mistake into a regression eval

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB 8736297..d8c6269), owner chose to capture

**Problem (AI draft):** When retro or close records an agent mistake as a learning, the prompt that caused it is lost, so nothing checks the mistake does not come back. Proposal: offer to save the prompt and the behaviour to check as an eval fixture, like PostHog's failures.md. Source: topic `01 Topics/Instruction Regression Evals.md`.

**KB sync 2026-12-11:** before blaming the model, read and label a sample of failing runs (task bug, check false negative, reward hack, agent failure); keep the failure prompts as a dev set. Source: `03 Playbooks/Agents/07 Running a Software Factory.md`, Signals to watch (CS329Z P10-5).

**KB sync 2026-12-19:** tests of model output check properties, never exact text, and run 5 or more times.

# Log

2026-12-09T02:18:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
2026-12-10T01:24:29Z [triage] Parked: Each new eval adds ongoing eval cost. Status parked. Review by 2027-03-10. Decided by Jayson De los Reyes.
2026-12-11T01:47:33Z [note] KB sync note, owner approved.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
