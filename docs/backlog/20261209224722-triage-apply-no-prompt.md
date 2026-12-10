---
title: "Triage apply line runs without a permission prompt"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: low
impact: medium
review_by:
---

# Triage apply line runs without a permission prompt

**Raw request:** PR #101 made the triage digest print the exact /kairyn:triage line, which runs backlog.py apply. That line was meant to apply with no permission prompt. The owner ran /kairyn:triage in an interactive kairyn session, typed the printed line, and a permission prompt appeared.

**Problem (AI draft):** The typed line makes the triage skill run one Bash call, `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py apply '<line>'`. Its only allow rule is the skill's `allowed-tools: Bash(python3:*)`. kairyn installs no other: no `permissions` in `.claude/settings.json` or a template, no PreToolUse hook, nothing in the CLAUDE.md block. ADR 0030 and the PR #101 grill (D2) kept it so. Most likely cause: the command, not the rule. The line is one quoted argument with `; ` between entries, and reasons with an apostrophe become `'\''`. Claude Code likely asks for a command it cannot parse as one simple call, even when a prefix rule matches. PR #101's headless check typed one short line from the eval fixture; the triage eval still allows `Bash(python3:*)` in turn 2, so it never tests this. Other causes: the interactive turn does not apply the skill's `allowed-tools`; the model adds a step (`cd … &&`, a `digest` rerun, a Read or an Edit after a `FAIL:`); in Orca, `${CLAUDE_PLUGIN_ROOT}` contains `Application Support`, and an unquoted path breaks the call (the owner's `rtk` hook leaves `python3` alone: checked). The exact prompt text is unknown: the owner can paste it at grill time. Fix: `apply` reads the line from a file or stdin (`apply --from <file>` written by `digest`, edited by the owner), so the command has no quoted line; add an eval turn with no `user_allows` and a reason with an apostrophe. We know it improved when a typed line with apostrophes applies in an interactive session with no prompt.

# Log

2026-12-09T22:47:22Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact medium proposed by the AI.
2026-12-10T01:24:27Z [triage] Kept: The owner hit the prompt; fix before the next /kairyn:triage. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
