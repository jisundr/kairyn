---
task: 2026-11-30-commit-idea-before-close
stage: gates
summary: "Gates run by hand: testing and contract pass; the evals gate runs only the close eval, by the owner's choice."
---

# Gates

Run by hand, not by `afk.py`.

| Gate | Result | Exit | Check |
|---|---|---|---|
| testing (`uv run pytest`) | pass | 0 | 1013 passed |
| contract (`claude plugin validate plugin`) | pass | 0 | Validation passed |
| budgets (`budgets.py`) | pass | 0 | CLOSE.md 499/500, task-lifecycle.md 1000/1000 |
| evals | see REVIEW.md | - | close eval only, by the owner's choice |
| accessibility, performance, observability, security | not set | - | - |
