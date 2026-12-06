---
task: 2026-12-06-anti-larp-mode
stage: gates
summary: "Review gates and .kairyn/afk.yml gates, run by hand on the branch head; the evals gate lists four dependent evals not run."
---

# Gates

`design`, `commits` and `sessions` are built in. The exit code decides, then the gate's AI check if `checks:` has one. `not set` means no command: never a pass.

| Gate | Result | Exit | Check |
|---|---|---|---|
| design | pass: `DESIGN.md` names each changed code file; `Stop` is not a new hook event | 0 | none |
| commits | pass: `feat` commits change no test file | 0 | none |
| sessions | pass: no Manual row | 0 | none |
| evals | fail: `check`, `init`, `milestones` and `tasks` depend on changed files and have no pass at this hash | 1 | none |
| testing | pass: `uv run pytest`, 1099 passed in 226.09s | 0 | none |
| contract | pass: `claude plugin validate plugin`, "Validation passed" | 0 | none |
| accessibility | not set | | |
| performance | not set | | |
| observability | not set | | |
| security | not set | | |
