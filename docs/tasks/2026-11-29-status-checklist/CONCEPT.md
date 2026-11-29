---
task: 2026-11-29-status-checklist
stage: grill
summary: "Grill of the status-checklist idea: show the owner what a kairyn task is doing, so they do not ask for status."
---

# Concept: Show a live checklist of task status

## Concept
Not confirmed yet.

## Decisions
- None yet. Round 1 asks Q1 (the problem), Q2 (who watches, from where) and Q3 (what the checklist lists).

## Terms
| Term | Meaning |
|---|---|
| status checklist | A list of task steps, each marked done, current or waiting. |
| milestones | The existing `milestones.py` log that a first mate session streams (ADR 0017). |

## Open branches
- Where the checklist shows: status line, a turn-end hook message, an Orca panel, or more than one. After Q2.
- How it relates to milestones: replace, extend or stay separate. After Q2.
- When it updates, and what it shows with no task. After Q3.
- How a user repo turns it on: a plugin cannot set `statusLine`, and init never overwrites. After the surface.

Approval: pending
