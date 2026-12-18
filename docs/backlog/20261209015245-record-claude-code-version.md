---
title: "Record the Claude Code version with the model and effort"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: low
impact: low
review_by:
---

# Record the Claude Code version with the model and effort

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** BUILD.md, the cost log and eval summary.md do not record the Claude Code CLI version, and an auto-update can shift eval results between runs. Proposal: write `claude --version` next to the model ID and effort. Overlap: this extends pin-effort-and-model-id (triaged) and shares its re-baseline eval run; it may fold into that idea at triage. The report proposed impact low to medium. Also from the 2026-12-09 sync (KB 8736297..d8c6269): record the always-loaded token count, and re-run the effort sweep at each model bump. Source: `03 Playbooks/Agents/08 Sandboxing Coding Agents.md`, `03 Playbooks/Agents/13 Auditing Instructions After a Model Upgrade.md` step 7.

**KB sync 2026-12-11:** the Claude Code version is one field of an eval protocol stored beside every score, with model ID, harness version, effort and attempts. Source: `03 Playbooks/Agents/04 Running an Agent Loop.md`, protocol beside every score (CS329Z P13-1).

**KB sync 2026-12-19:** a model ID is promoted only when the packaged eval suite passes against a pinned baseline, with the Claude Code version recorded.

# Log

2026-12-09T01:52:45Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact low proposed by the AI.
2026-12-10T01:24:28Z [triage] Kept: Fold into pin-effort-and-model-id; shares its re-baseline eval run. Status triaged. Effort low, impact low confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-11T01:47:33Z [note] KB sync note, owner approved.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
