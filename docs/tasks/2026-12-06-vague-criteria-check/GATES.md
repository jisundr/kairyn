---
task: 2026-12-06-vague-criteria-check
stage: gates
summary: "Gates run by hand: testing and contract pass; evals pass for requirements, the rest not run by the owner's choice."
---

# Gates

| Gate | Result | Exit | Check |
|---|---|---|---|
| design | pass | - | by hand: each AC has a task and a test |
| evals | fail: `build`, `gates`, `review`, `milestones`, `tasks`, `check`, `init` have no pass at this hash; not run by the owner's choice. `requirements` (run 20261207T002526Z) and `upgrade` (run 20261207T005203Z) pass. | 1 | - |
| testing | pass: `uv run pytest`, 1207 passed | 0 | - |
| contract | pass: `claude plugin validate plugin` | 0 | - |
| accessibility | not set | - | - |
| performance | not set | - | - |
| observability | not set | - | - |
| security | not set | - | - |
