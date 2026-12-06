---
task: 2026-12-06-anti-larp-mode
stage: requirements
summary: "A Stop hook script blocks a worker's result claim unless this session ran the named command and its result backs the claim."
---

# Requirements: Anti-larp mode, slice 1: the evidence check

## Problem statement
A worker can end its turn with "tests pass", "fixed" or "done" and no proof. Nothing checks it today; a reader trusts the words. The owner wants a script, not a wording rule, to stop a claim the session log does not back.

## Scope
In: a Stop hook script in the plugin that checks the claims in the worker's final message against its session log. (D1, D2)
In: script tests with fixture session logs. (D3)
Out: `agent_mode`, coach mode, the Coding Challenges flow and its evals: slice 2. (D4)
Out: claims in files (BUILD.md, REVIEW.md) and in subagent sessions. (A3)
Out: a check that the run came after the last code edit. (A6)

## Requirements
- R1: When a worker ends its turn in a repo with `.kairyn/`, the evidence check shall read the claims in its final message. (D1, A1)
- R2: The evidence check shall treat as a claim each sentence that says a result: pass, passes, passed, passing, green, works, fixed, done, or a form of them. (D2, A2)
- R3: The evidence check shall not treat as a claim a negated sentence, a question, or text in a code span, code block or quote. (A2)
- R4: If a claim names no command in backticks, the evidence check shall block it. (D2)
- R5: If no Bash run in this session's log has the named command, the evidence check shall block the claim. (D2, A4)
- R6: If the last run of the named command exited non-zero, the evidence check shall block the claim. (D2)
- R7: If the last run of the named command pipes its output or masks its exit code (`|`, `||`, `; true`), the evidence check shall block the claim. (D2, A5)
- R8: If a "fixed" claim's command has no failed run before its last, passing run, the evidence check shall block the claim. (D2)
- R9: When the evidence check blocks, it shall name each blocked claim, its command and what is missing. (D2)
- R10: While the evidence check is active, afk.py sessions shall get it too; `KAIRYN_MILESTONES=off` shall not turn it off. (D1)
- R11: If the evidence check meets an error or an unreadable log, it shall not block, and it shall exit 0. (A7)
- R12: The evidence check shall match a command with an `rtk` or `rtk proxy` prefix the same as the command without it, in both directions. (D5)

## Non-functional needs
- Accessibility: not applicable: no user interface.
- Performance: the hook ends in under 1 s on a 20 MB session log. (A8)
- Security: not applicable: it reads only the session's own log and writes nothing.
- Observability: the block reason (R9) is the record.

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | "Worker" means every Claude Code session in a repo with `.kairyn/`: interactive, AFK and dispatched. | owner |
| A2 | assumption | The claim words of R2 and the exclusions of R3 are enough for slice 1. | owner |
| A3 | assumption | Only the final message of the main session is checked. | owner |
| A4 | assumption | A run matches when its command equals the named one after whitespace is normalized. A `cd <dir> &&` prefix is allowed. | design |
| A5 | assumption | A piped or masked exit code does not back a claim, so `pytest | tail` does not count. | owner |
| A6 | assumption | A run before a later edit still counts in slice 1. | owner |
| A7 | assumption | Like the other kairyn hooks, an error fails open. | owner |
| A8 | assumption | 1 s is a fair limit for one read of the log. | design |
| K1 | risk | A worker can reword a claim to avoid the claim words. The check catches the common words only. | owner |
| K2 | risk | "done" about a document ("requirements done") is blocked until the worker names a command or rewords it. | owner |
| K3 | risk | A rewriting hook other than `rtk` changes the logged command, so a match fails. | design |
| K4 | risk | A worker that keeps the claim and never runs the command blocks on each stop. afk.py time and cost limits end it. | build |

## Acceptance criteria
- [ ] A pytest runs the hook on a fixture log and final message for each case below. (R1)
- [ ] Claim words block or pass; negations, questions, code and quotes are not claims. (R2, R3)
- [ ] A claim with no backticked command blocks and says "names no command". (R4, R9)
- [ ] A claim whose command never ran blocks and names the command. (R5, R9)
- [ ] A claim whose last run failed blocks and gives its exit code. (R6, R9)
- [ ] A claim whose last run pipes or masks its exit code blocks. (R7)
- [ ] "fixed" with fail then pass passes; with pass only, it blocks. (R8)
- [ ] A backed claim, and a message with no claims, give no block. (R1)
- [ ] With `KAIRYN_MILESTONES=off`, the hook still blocks; with no `.kairyn/`, it does not. (R10, A1)
- [ ] A missing or broken log gives exit 0 and no block. (R11)
- [ ] A claim that names `git status` matches a logged `rtk git status`, and one that names `rtk proxy pytest` matches a logged `pytest`. (R12)
- [ ] A pytest times the hook on a 20 MB fixture log: under 1 s. (A8)
- [ ] `plugin/hooks/hooks.json` lists the hook under `Stop`; `claude plugin validate plugin` passes. (R1)

## Open questions and answers
- Q1: Are A1, A2, A3, A5, A6 and A7 right? A: Yes, as written (Jayson De los Reyes, via the coordinator, 2026-12-06).
- Q2: Does a command that a hook prefixed with `rtk` match? A: Yes, in both directions. See D5 and R12 (Jayson De los Reyes, via the coordinator, 2026-12-06).

Approval: Jayson De los Reyes, 2026-12-06T08:29:49Z, "Approved, with one change: match commands that a rewriting hook prefixed with rtk (for example `rtk git status` or `rtk proxy pytest`) the same as the plain command, in both directions (owner, via the coordinator, 2026-12-06)"
