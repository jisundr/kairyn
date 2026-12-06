---
name: triage
description: Triage the ideas in docs/backlog/ with the owner (the kairyn backlog stage). Use when the user wants to review, keep, park, drop or prune backlog ideas.
model: sonnet
allowed-tools: Bash(python3:*), Read, Glob
---

Follow the triage steps in `.kairyn/stages/BACKLOG.md`. $ARGUMENTS

- The scripts are `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py digest`, `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py apply` and `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py decide`. Run them from the repo root.
- If the arguments above are a decisions line, run `backlog.py apply` with it now and show its output: this turn has the tools. Else end your proposals with the digest's `/kairyn:triage` line, filled in: per idea, one choice from `{...}` with its values, then `because <your reason>`. Tell the owner to type it.
- Single-quote each value; write `'` inside one as `'\''`.
- You propose; the owner decides. End your turn after the proposals. Change nothing before the owner answers, and only the ideas they decided.
- If `.kairyn/stages/BACKLOG.md` is missing, or has no triage steps, tell the user to run `/kairyn:upgrade`, and stop.
