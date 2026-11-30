# Backlog

Options, not commitments. They follow the playbook `03 Playbooks/SDLC/00 Managing the Idea Backlog.md` in the private `../knowledge-base`, read only if `../knowledge-base` exists. Naming, statuses, Next and Parked: [TRIAGE.md](TRIAGE.md).

## Triaged ideas

Closed ideas are in `CHANGELOG.md`. Inbox: `grep -lx 'status: inbox' docs/backlog/*.md`.

| Idea | Effort | Impact | Notes |
|---|---|---|---|
| [backlog.py decide does not check the current status](20261128124832-decide-checks-status.md) | low | medium | |
| [Triage asks a permission prompt for the owner's decisions](20261128124832-triage-permission-prompt.md) | low | medium | |
| [afk.py opens the pull request against the checkout's branch](20261129091633-afk-pr-base-from-checkout.md) | low | medium | script only; also covers the review diff base (merged afk-home-checkout-on-main) |
| [Gate changes to a released entry of release-hashes.json](20261129091633-gate-released-release-hashes.md) | low | medium | script only (a test) |
| [Ban git diff main in Test plan commands](20261129091633-ban-git-diff-main-in-test-plans.md) | low | medium | script only (design-gate lint) |
| [Close keeps an idea that was never committed](20261129091633-commit-idea-before-close.md) | low | medium | script only |
| [retro.py fits says FITS for a pinned stage file](20261129091633-retro-fits-misses-pinned-stages.md) | low | medium | script only |
| [Script the approval write so it replaces only the last pending line](20261129091633-approval-write-replaces-last-line.md) | medium | medium | needs evals (_approval.md) |
| [Product grill hardening: evidence labels, eval PATH, the three kinds](20261129120217-product-grill-hardening.md) | medium | medium | needs evals |
| [The multi-turn grill eval must accept an early restatement](20261129091633-grill-eval-accepts-early-restatement.md) | low | medium | needs an eval run (evals/ only) |
| [Run budgets.py before an eval](20261129091633-budgets-before-eval.md) | low | low | dev repo only; no plugin change |
| [Anti-larp mode: no faked understanding or faked results](20261130112720-anti-larp-mode.md) | high | medium | not yet grilled; the owner grills it before anything is built |
