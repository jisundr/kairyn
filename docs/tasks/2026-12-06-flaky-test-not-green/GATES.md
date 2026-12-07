---
task: 2026-12-06-flaky-test-not-green
stage: gates
summary: "Gates run by hand on the branch head: testing and contract pass; the evals gate lists six evals, not run by the owner's choice."
---

# Gates

| Gate | Result | Exit | Check |
|---|---|---|---|
| design | pass: `DESIGN.md` names each changed code file; no new hook event | 0 | none |
| commits | pass: the `feat(T1)` commit changes no test file | 0 | none |
| sessions | pass: no Manual row | 0 | none |
| evals (`KAIRYN_BASE=<merge base with origin/main> python3 scripts/evals_gate.py`) | not run, owner's choice (as on PR #98) | 1 | lists `build`, `check`, `gates`, `init`, `review`, `upgrade` |
| testing (`uv run pytest`) | pass | 0 | 1159 passed |
| contract (`claude plugin validate plugin`) | pass | 0 | Validation passed |
| accessibility, performance, observability, security | not set | - | - |
