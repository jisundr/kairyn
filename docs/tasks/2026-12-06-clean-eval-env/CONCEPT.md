---
task: 2026-12-06-clean-eval-env
stage: grill
summary: "Every eval session runs clean (no owner PATH, settings, hooks or plugins); AFK and eval sessions pin effort and record the model ID."
---

# Concept: Clean eval sessions, pinned effort and recorded model ID

## Concept
Every eval `claude` session uses the clean PATH of `runner.clean_env` and loads no user settings, so only kairyn's own plugin (`--plugin-dir`) loads. A test fails when an eval path skips this. `afk.py` gets a per-stage effort table next to `MODELS`, set to what each stage gets today, so nothing changes now but a default change cannot slip in. Each AFK run records the model ID that answered and the effort in its cost log, and eval summaries record them too. One re-baseline run of all evals at 10 runs follows the change, after the owner sets a cost cap.

## Decisions
- D1: Every eval session uses the clean PATH from `runner.clean_env` (system folders and a bin with only `claude`). (owner)
- D2: Every eval session loads no user settings: none of the owner's settings, hooks or plugins load, only kairyn's own (`--plugin-dir`). (owner)
- D3: A test fails if any eval path that starts `claude` skips D1 or D2. (owner)
- D4: A per-stage effort table next to `MODELS` in `afk.py`, set to what each stage effectively gets today. Record how that was found. (owner)
- D5: Each AFK run records the model ID that answered and the effort in the cost log (or BUILD.md). (owner)
- D6: Eval summaries record the model ID and the effort. (owner)
- D7: Check the claude CLI's current `--effort` flag and session JSON fields; do not assume them. (owner)
- D8: One re-baseline run of all evals at 10 runs after the change. Before any eval, send a per-eval cost estimate with a 20-60% margin over `summary.md` figures. The owner sets the cap. (owner)

## Terms
| Term | Meaning |
|---|---|
| eval path | A place in `evals/` that starts a `claude` process. |
| user settings | The settings, hooks, plugins, skills, CLAUDE.md and MCP servers of the user's Claude config folder. |
| effort | The value of the claude CLI `--effort` flag: low, medium, high, xhigh or max. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-12-06T23:50:08Z, "Grill answers (owner, 2026-12-07), approved via the coordinator."
