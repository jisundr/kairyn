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
| [Flag agent edits to executable config](20261206082857-gate-executable-config.md) | low | high | afk.py built-in path list; script tests, no evals |
| [A test that passes only on re-run is flaky, not green](20261206082858-flaky-test-not-green.md) | low | medium | afk.py; one line in BUILD.md and GATES.md (evals) |
| [AFK sessions pin the effort level and record the model ID](20261206082858-pin-effort-and-model-id.md) | low | medium | one re-baseline eval run, shared with clean-eval-env |
| [A human can review the tests before the code is written](20261206082858-review-tests-before-code.md) | medium | high | opt-in; reuses the (approval) stop |
| [A script flags vague words in acceptance criteria](20261206082858-vague-criteria-check.md) | low | medium | script check; hedge-words-in-backticks is parked |
| [Every eval runs with a clean PATH and no user settings](20261206085742-clean-eval-env.md) | low | medium | dev repo only; extends runner.clean_env (#102); overlaps product-grill-hardening (eval PATH) |

Rechecked 2026-12-06 against knowledge-base `e997294` (from `be5dbfa`): captured ten inbox ideas, afk-sandbox-check to vague-criteria-check. The next sync starts from `e997294`.
