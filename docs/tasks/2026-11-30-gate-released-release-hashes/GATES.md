---
task: 2026-11-30-gate-released-release-hashes
stage: gates
summary: "Review gates and .kairyn/afk.yml gates, run by hand on the branch head."
---

# Gates

`design`, `commits` and `sessions` are built in. The exit code decides, then the gate's AI check if `checks:` has one. `not set` means no command: never a pass.

| Gate | Result | Exit | Check |
|---|---|---|---|
| design | pass (after F1: `DESIGN.md` T2 now names `tests/test_github_files.py`) | 0 | none |
| commits | pass: `feat` commits change no test file | 0 | none |
| sessions | pass: AC7 is Manual, run on the pull request's CI | 0 | none |
| evals | not triggered: no file under `plugin/` changed | 0 | none |
| testing | pass: `uv run pytest`, 1000 passed in 191.47s | 0 | none |
| contract | pass: `claude plugin validate plugin`, "Validation passed" | 0 | none |
| accessibility | not set | | |
| performance | not set | | |
| observability | not set | | |
| security | not set | | |
