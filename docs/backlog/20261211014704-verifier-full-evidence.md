---
title: "Review verifier gets the full evidence or rejects"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-11
effort: low
impact: medium
review_by:
---

# Review verifier gets the full evidence or rejects

**Raw request:** From the knowledge-base sync of 2026-12-11 (KB d8c6269..4081a48), owner chose to capture

**Problem (AI draft):** The AFK reviewer can approve on a cut-down diff: `clip_diff` in afk.py cuts a long diff and keeps only the file list, and nothing makes the reviewer reject. Proposal: give the review verifier the full diff, gate output and logs, and make it reject when evidence is truncated or missing; the verifier gains nothing when the work is accepted. Source: `03 Playbooks/Agents/07 Running a Software Factory.md`, Gates 8 (CS329Z P16-6).

**KB sync 2026-12-19:** an AI reviewer finding records its class and evidence, and no hard-to-reverse fix is applied on its word alone.

# Log

2026-12-11T01:47:04Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
2026-12-18T23:58:08Z [triage] Kept: clip_diff cuts at 60000 characters with no reject, a script fix. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
