---
description: Show the open kairyn task in Claude Code's task list (turns the task tools on for you in this repo)
model: haiku
allowed-tools: Bash(python3:*)
---

Turn the task tools on for this repository. The script does the work; do not edit settings by hand.

1. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tasklist.py setup --root .` from the repo root.
2. Report its line exactly. `ADDED:` means the user starts a new session. `SET:` names the file that already sets it; nothing changed.
3. If it prints `FAIL:`, report the line. Do not create or edit files to work around it.
