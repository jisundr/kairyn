# 36. A Stop hook commits a task's source idea at requirements approval

Date: 2026-12-01

## Status
Accepted

## Context
Task 2026-11-30-commit-idea-before-close. Close deletes only an idea with `status: committed`. An idea that reached a task without `backlog.py commit` stayed after close, and nobody saw it. The owner chose to fix it at the source (D1), and close warns and keeps such an idea (D2).

## Decision
- `backlog.py sync` commits the source idea of each task whose `REQUIREMENTS.md` has an approval line. The source idea is the one `STATE.md` names, else one that links the task, else one with the task slug. Close uses the same match.
- The plugin's `Stop` hook runs `backlog.py hook`, which runs sync after every turn. Option A: a `PostToolUse` hook on Edit and Write misses an approval written with Bash, and a stage instruction can be skipped.
- The hook catches every error and exits 0, so it never fails a turn.
- `close.py` prints `UNCOMMITTED:` for a matching idea that is not committed or dropped, and keeps it.

## Consequences
- The hook runs in every session of every consumer repo, and writes idea files with no user turn.
- The commit happens at the end of the approval turn. A session with plugin hooks off never syncs; close still warns.
- A new idea with the slug of a live task whose requirements are approved is committed by the next Stop (F1, accepted).
