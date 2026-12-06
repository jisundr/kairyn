---
task: 2026-12-06-anti-larp-mode
stage: gates
summary: "Review gates and .kairyn/afk.yml gates, run by hand on the branch head; every gate set passes."
---

# Gates

`design`, `commits` and `sessions` are built in. The exit code decides, then the gate's AI check if `checks:` has one. `not set` means no command: never a pass.

| Gate | Result | Exit | Check |
|---|---|---|---|
| design | pass: `DESIGN.md` names each changed code file; `Stop` is not a new hook event | 0 | none |
| commits | pass: `feat` commits change no test file | 0 | none |
| sessions | pass: no Manual row | 0 | none |
| evals | pass: `KAIRYN_BASE=<merge base with origin/main> scripts/evals_gate.py`, each dependent eval has a pass (see REVIEW.md) | 0 | none |
| testing | pass: `uv run pytest`, 1123 passed in 235.56s | 0 | none |
| contract | pass: `claude plugin validate plugin`, "Validation passed" | 0 | none |
| accessibility | not set | | |
| performance | not set | | |
| observability | not set | | |
| security | not set | | |
