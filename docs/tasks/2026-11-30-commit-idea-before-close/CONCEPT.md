---
task: 2026-11-30-commit-idea-before-close
stage: grill
summary: "Requirements approval commits the task's source idea; close warns on and keeps a matching idea that is not committed."
---

# Concept: Close keeps an idea that was never committed

## Concept
Close deletes only an idea with `status: committed` (close.py:231). An idea that reaches a task without `backlog.py commit` stays after close, and nobody sees it. Fix it at the source: when the owner approves a task's requirements, kairyn sets the task's source idea to `status: committed` automatically. Close also warns on a matching idea that is not committed and keeps it. Close never deletes such an idea silently.

## Decisions
- D1: Fix at the source. When the owner approves a task's requirements, its source idea gets `status: committed` automatically. (owner)
- D2: Close prints a warning for a matching idea that is not committed and keeps it. Close never deletes it silently. (owner)

## Terms
| Term | Meaning |
|---|---|
| source idea | The `docs/backlog/` idea a task came from: the idea that the task's `STATE.md` names, or that links or matches the task as close.py finds it. |
| matching idea | An idea that close.py links to the task (a `tasks/<task>/` link or the same slug). |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-11-30T13:13:44Z, "Grill answers recorded and approved by the owner via the coordinator: fix at the source, and close warns and keeps."
