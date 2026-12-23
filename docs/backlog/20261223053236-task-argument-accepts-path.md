---
title: "Task arguments accept the docs/tasks/ path"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-23
effort: low
impact: medium
review_by:
---

# Task arguments accept the docs/tasks/ path

**Raw request:** `afk.py run` doubles docs/tasks/ when its task argument already contains it. (reported by an agent working on a Tauri + Vite repo, via the coordinator, 2026-12-23)

**Problem (AI draft):** Confirmed on 1985ed1 with a script run: `afk.py run docs/tasks/<task>` prints `FAIL: no task folder docs/tasks/docs/tasks/<task>/` and exits. It refuses any argument with a slash (plugin/scripts/afk.py:1195-1197); only the message has the doubled path, nothing is written there. `close.py check` does the same (close.py:66-68). The skills ask for `<task folder>` (skills/build/SKILL.md:4, _approval.md:8), so a path is a natural thing to type or tab-complete. By reading only: `tasklist.py watch` with a path finds no STATE.md and waits with no end (tasklist.py:277-283). Proposal: one shared helper strips a leading `docs/tasks/` and a trailing slash in all three scripts, and still refuses any other slash. Script tests only.

# Log

2026-12-23T05:32:36Z [capture] Captured for an agent, via the coordinator. Status inbox. Effort low, impact medium proposed by the AI.
