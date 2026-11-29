---
task: 2026-11-29-status-checklist
stage: gates
summary: "Review gates from afk.py's own gate functions on this branch, then the .kairyn/afk.yml commands. Evals run after review."
---

# Gates

`design`, `commits` and `sessions` are built in. The exit code decides, then the gate's AI check if `checks:` has one. `not set` means no command: never a pass.

| Gate | Result | Exit | Check |
|---|---|---|---|
| design | pass | - | built in |
| commits | pass | - | built in |
| sessions | pass | - | built in |
| evals | pass | 0 | built in: `scripts/evals_gate.py`; runs 20261129T084424Z and 20261129T085023Z |
| testing | pass | 0 | `uv run pytest`: 949 passed |
| contract | pass | 0 | `claude plugin validate plugin` |
| accessibility | not set | - | - |
| performance | not set | - | - |
| observability | not set | - | - |
| security | not set | - | - |
