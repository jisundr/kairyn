---
title: "An AFK run warns when its task files or afk.yml differ from the checkout"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-23
effort: medium
impact: high
review_by:
---

# An AFK run warns when its task files or afk.yml differ from the checkout

**Raw request:** The worktree copies the task folder only once, so later edits do not reach it. Readiness reads afk.yml from the base branch, not from the task branch. (reported by an agent working on a Tauri + Vite repo, via the coordinator, 2026-12-23)

**Problem (AI draft):** (1) Task folder, confirmed and by design: it is copied only when the branch is new or the worktree has no such folder (plugin/scripts/afk.py:385-389). The docstring says "STATE.md there is the truth" (afk.py:13), and afk-run.md says "Fix the cause on `kairyn/<task>`". (2) afk.yml, confirmed in part: it is read from the `kairyn/<task>` worktree (afk.py:643-645), so an edit committed on that branch does count. But that branch starts at origin's default branch (afk.py:676-679), so an edit on the person's own feature branch does not. ADR 0035: "The branch of the home checkout has no effect." A script run on 1985ed1 showed this: a DESIGN.md edit in the checkout did not reach the worktree; a fixed gate stayed failing when committed on a feature branch, and also after a push to main, because the worktree existed by then. The gap is the silence: nothing says which copy was read, and with an origin the first-run hint "commit the file, then run again" (afk.py:1072) is not enough. Proposal: keep the design; on each run, print one line per task file or afk.yml that differs from the checkout, with the path to edit; fix the hint. The owner may prefer a sync flag. Script tests only. Related: worktrees-outside-git.

# Log

2026-12-23T05:32:37Z [capture] Captured for an agent, via the coordinator. Status inbox. Effort medium, impact high proposed by the AI.
