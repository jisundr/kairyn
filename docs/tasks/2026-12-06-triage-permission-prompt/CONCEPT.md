---
task: 2026-12-06-triage-permission-prompt
stage: grill
summary: "The triage digest ends with the exact /kairyn:triage <decisions> line, so the owner's decisions apply in the skill's own turn with no prompt."
---

# Concept: Triage applies the owner's decisions with no permission prompt

## Concept
The triage digest ends with the exact `/kairyn:triage <decisions>` line for the owner to type (D1). The owner's decisions then apply inside the skill's own turn, under its allowed-tools, with no permission prompt (D1). Settings and allow lists stay as they are (D2). A script test checks that the digest prints that line, and one manual check in a real session confirms there is no prompt (D3).

## Decisions
- D1: The triage digest ends with the exact `/kairyn:triage <decisions>` line for the owner to type, so the decisions apply inside the skill's own turn (its allowed-tools) with no permission prompt. (user)
- D2: Settings and allow lists stay as they are. (user)
- D3: A script test checks that the digest prints that line. One manual check in a real session is a manual row in the PR test plan. (user)
- D4: Cost cap $5. A model-judged eval needs the owner's approval with its cost first. (user)

## Terms
| Term | Meaning |
|---|---|
| digest | The output of `backlog.py digest` and the triage reply that shows it with proposals. |
| decisions line | The `/kairyn:triage <decisions>` line at the end of the digest. |
| own turn | The turn a skill runs in; its `allowed-tools` apply only there. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-12-06T08:26:09Z, "Grill answer approved by the owner, via the coordinator, 2026-12-06"
