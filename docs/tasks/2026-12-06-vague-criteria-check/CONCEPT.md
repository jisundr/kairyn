---
task: 2026-12-06-vague-criteria-check
stage: grill
summary: "A script fails an acceptance criterion with a vague word from a small list, unless it has a number, limit or unit."
---

# Concept: A script flags vague words in acceptance criteria

## Concept
A script reads the acceptance criteria in a task's REQUIREMENTS.md. A criterion with a word from a small vague-word list fails, unless it also has a number, limit or unit. The check runs at AFK readiness and at requirements approval. Each FAIL line names the criterion and the word. The change is a script with pytest tests: no stage wording change and no paid eval.

## Decisions
- D1: The vague-word list is: fast, quick, easy, simple, intuitive, user-friendly, seamless, robust, efficient, flexible. (owner)
- D2: A criterion with a listed word fails, unless it also has a number, limit or unit, for example "under 2 s" or "at most 3 steps". (owner)
- D3: The check runs at readiness and at requirements approval. (owner)
- D4: The FAIL line names the criterion and the word. (owner)
- D5: Script only, proved by pytest. No stage wording change. No paid eval. (owner)
- D6: Cost cap $5. Ask the owner before any paid eval. (owner)

## Terms
| Term | Meaning |
|---|---|
| criterion | One list item under `## Acceptance criteria` in REQUIREMENTS.md. |
| vague word | A word from the D1 list. |
| readiness | The check `afk.py` runs before the first AFK stage. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-12-06T23:48:05Z, "Grill answers (owner, 2026-12-07), via the coordinator: a small word list; a criterion with one fails unless it has a number, limit or unit; runs at readiness and at requirements approval; script only."
