# Backlog

Options, not commitments. They follow the playbook `03 Playbooks/SDLC/00 Managing the Idea Backlog.md` in the private `../knowledge-base`, read only if `../knowledge-base` exists. Naming, statuses, Next and Parked: [TRIAGE.md](TRIAGE.md).

## Triaged ideas

Closed ideas are in `CHANGELOG.md`. Inbox: `grep -lx 'status: inbox' docs/backlog/*.md`.

| Idea | Effort | Impact | Notes |
|---|---|---|---|
| [Script the approval write so it replaces only the last pending line](20261129091633-approval-write-replaces-last-line.md) | medium | medium | needs evals (_approval.md) |
| [Product grill hardening: evidence labels, eval PATH, the three kinds](20261129120217-product-grill-hardening.md) | medium | medium | needs evals |
| [Run budgets.py before an eval](20261129091633-budgets-before-eval.md) | low | low | dev repo only; no plugin change |
| [AFK runs with skipped permissions only in a sandbox](20261206082857-afk-sandbox-check.md) | medium | high | afk.py and afk.yml; script tests |
| [A human can review the tests before the code is written](20261206082858-review-tests-before-code.md) | medium | high | opt-in; reuses the (approval) stop |

Rechecked 2026-12-09 against knowledge-base `d8c6269` (from `8736297`): captured five inbox ideas, audit-own-instructions to review-asks-context-used, and folded the token count and effort sweep into record-claude-code-version. The next sync starts from `d8c6269`.
