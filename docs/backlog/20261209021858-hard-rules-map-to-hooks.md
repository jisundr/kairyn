---
title: "A test maps each hard rule to the hook or script that enforces it"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: medium
impact: medium
review_by:
---

# A test maps each hard rule to the hook or script that enforces it

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB 8736297..d8c6269), owner chose to capture

**Problem (AI draft):** Hard rules in kairyn's CLAUDE.md block and stage instructions may exist only as prose, and a model change can make prose slip. Proposal: a pytest that maps each hard rule to the hook or script that enforces it and fails on a hard rule with no enforcement. Overlap: related to afk-sandbox-check and gate-executable-config, but not a duplicate of either. Source: topic `01 Topics/Model-Upgrade Audit for Instruction Files.md` (hard-rules row), `03 Playbooks/Agents/13 Auditing Instructions After a Model Upgrade.md` step 6.

**KB sync 2026-12-19:** a violation probe (headless run) for each non-negotiable rule against the full-size file; a rule that fails its probe becomes a hook.

# Log

2026-12-09T02:18:58Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
2026-12-10T01:24:28Z [triage] Kept: Script check that hard rules are enforced, not prose only. Status triaged. Effort medium, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-12-18T23:34:30Z [note] KB sync note, owner approved.
