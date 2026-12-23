---
title: "Create AFK worktrees outside .git"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-21
effort: medium
impact: high
review_by:
---

# Create AFK worktrees outside .git

**Raw request:** Found in a Vite + Vitest repo: /kairyn:build readiness runs the testing gate on the base commit in the worktree at <repo>/.git/kairyn/worktrees/<task>. Vite denies every path under **/.git/** by default (server.fs.deny), so vitest there fails with "Cannot find module /src/...test.tsx". The same 101 tests pass in a normal checkout and in the kairyn worktree with fs.deny cleared. Because of this, that repo builds tasks by hand without afk.py, so the commits, design and sessions gates never ran on its PRs. (reported by an agent, via the coordinator, 2026-12-21)

**Problem (AI draft):** afk.py puts each task worktree under the git common dir, and tools that refuse paths inside .git break there. Readiness then fails on every Vite repo, so /kairyn:build cannot start and the user falls back to building by hand, which also skips the built-in review gates. Proposal: create worktrees outside .git, for example a sibling folder of the repo or the OS temp dir, and update every reader of the old path (afk.py, tasklist.py, close and its worktree cleanup). Script tests, plus one that runs a gate needing a path outside .git. Effort low-medium: the path is one function, but readers and existing worktrees must move. Related: afk-gates-without-afk-run (gates for tasks afk.py cannot run), close-removes-afk-worktree.

# Log

2026-12-21T11:29:53Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort medium, impact high proposed by the AI.
2026-12-23T05:32:37Z [note] Source corrected: reported by an agent, not the owner; the effort is an AI proposal. Reported again in a gap list from a Tauri + Vite repo, maybe the same sighting.
