---
title: "AFK sessions pin the effort level and record the model ID"
status: committed
requester: "Jayson De los Reyes"
date: 2026-12-06
effort: low
impact: medium
review_by:
---

# AFK sessions pin the effort level and record the model ID

**Raw request:** From the knowledge-base sync of 2026-12-06 (KB be5dbfa..e997294), owner chose to capture

**Problem (AI draft):** `MODELS` in afk.py uses the `opus` and `sonnet` aliases with no `--effort`, so a CLI or model default change silently changes every run, and the model ID that answered is not recorded. Proposal: pass `--effort` per stage next to `MODELS` (ADR 0019 sets the model per stage); record model ID and effort in BUILD.md or the cost log, and in eval summaries. Needs a re-baseline eval run. Source: `03 Playbooks/Inference/01 Adding Model Routing.md`, topic `01 Topics/Effort and Thinking Settings (Claude).md`.

**KB sync 2026-12-11:** store the eval protocol beside every score: model ID, harness and version, effort, attempts. Source: `03 Playbooks/Agents/04 Running an Agent Loop.md`, protocol beside every score (CS329Z P13-1). Also on record-claude-code-version.

# Log

2026-12-06T08:28:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-06T22:30:54Z [triage] Kept: the opus and sonnet aliases drift silently, pair it with clean-eval-env to share one re-baseline eval run. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-07T01:18:31Z [commit] Committed by Jayson De los Reyes at requirements approval. Task docs/tasks/2026-12-06-clean-eval-env/. Status committed.
2026-12-11T01:47:33Z [note] KB sync note, owner approved.
