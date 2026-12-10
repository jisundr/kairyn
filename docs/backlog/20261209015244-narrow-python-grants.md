---
title: "Narrow the Bash(python3:*) tool grants"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: medium
impact: medium
review_by: 2027-03-10
---

# Narrow the Bash(python3:*) tool grants

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** 13 skill and command files grant `Bash(python3:*)`, which pre-approves any Python code, not only kairyn's scripts. Proposal: narrow each grant to the plugin script it runs, after checking that such a pattern works in plugin `allowed-tools`; add a pytest lint that fails a bare interpreter wildcard. Needs the evals of every touched skill, or a smoke subset. Source: `03 Playbooks/Agents/02 Writing Agent Instruction Files.md`, `03 Playbooks/Agents/08 Sandboxing Coding Agents.md`.

# Log

2026-12-09T01:52:44Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact medium proposed by the AI.
2026-12-10T01:24:29Z [triage] Parked: Needs evals of every touched skill; wait for triage-apply-no-prompt to show how grant patterns behave. Status parked. Review by 2027-03-10. Decided by Jayson De los Reyes.
