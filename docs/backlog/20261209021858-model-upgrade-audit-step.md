---
title: "A kairyn step that audits a user's instructions after a model upgrade"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: high
impact: high
review_by: 2027-03-10
---

# A kairyn step that audits a user's instructions after a model upgrade

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB 8736297..d8c6269), owner chose to capture

**Problem (AI draft):** A user's CLAUDE.md and .kairyn files pile up lines for older models, and kairyn has no step that trims them. Proposal: an optional stage or /kairyn:upgrade step that runs playbook 13 in the user's repo: sort each line into model calibration, codebase fact, outside-repo fact or hard rule, cut one line at a time, move hard rules into hooks, and commit a baseline file. The report proposed impact medium to high. Source: `03 Playbooks/Agents/13 Auditing Instructions After a Model Upgrade.md`, topic `01 Topics/Model-Upgrade Audit for Instruction Files.md`.

**KB sync 2026-12-19:** a model ID is promoted only when the packaged eval suite passes against a pinned baseline, with the Claude Code version recorded.

# Log

2026-12-09T02:18:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort high, impact high proposed by the AI.
2026-12-10T01:24:29Z [triage] Parked: High effort; kairyn's own audit first. Status parked. Review by 2027-03-10. Decided by Jayson De los Reyes.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
