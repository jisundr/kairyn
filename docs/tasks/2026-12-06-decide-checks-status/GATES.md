---
task: 2026-12-06-decide-checks-status
stage: gates
summary: "Gates run by hand: testing, contract and budgets pass; the evals gate lists 9 evals, not run by the owner's choice."
---

# Gates

Run by hand, not by `afk.py`.

| Gate | Result | Exit | Check |
|---|---|---|---|
| testing (`uv run pytest`) | pass | 0 | 1072 passed |
| contract (`claude plugin validate plugin`) | pass | 0 | Validation passed |
| budgets (`budgets.py`) | pass | 0 | OK: all files within budget |
| evals (`scripts/evals_gate.py`) | not run, owner's choice | 1 | lists `check`, `close`, `grill`, `idea`, `init`, `product`, `requirements`, `triage`, `upgrade` |
| accessibility, performance, observability, security | not set | - | - |
