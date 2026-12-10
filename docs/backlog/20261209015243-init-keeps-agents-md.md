---
title: "Init must not turn off an existing AGENTS.md"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: low
impact: high
review_by:
---

# Init must not turn off an existing AGENTS.md

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** init.sh writes CLAUDE.md when it is missing and never looks for AGENTS.md. The KB says Claude Code reads AGENTS.md only when there is no CLAUDE.md, so init could silently stop a repo's AGENTS.md rules from loading. This claim comes from the KB and still needs checking against the Claude Code docs. Proposal: when AGENTS.md exists and CLAUDE.md does not, init writes a CLAUDE.md that starts with `@AGENTS.md`, then the kairyn block; verify-init.sh checks it. Impact is high for repos with AGENTS.md. Source: `03 Playbooks/Agents/02 Writing Agent Instruction Files.md`.

# Log

2026-12-09T01:52:43Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact high proposed by the AI.
2026-12-10T01:24:27Z [triage] Kept: Verify the AGENTS.md claim against the Claude Code docs at grill. Status triaged. Effort low, impact high confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
