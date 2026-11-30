---
task: 2026-11-30-afk-pr-base-from-checkout
stage: gates
summary: "Gates run by hand: testing and contract pass; evals skipped by the coordinator, because the eval fixtures reach only the unchanged no-origin path."
---

# Gates

| Gate | Result | Exit | Check |
|---|---|---|---|
| design | pass: `DESIGN.md` names each changed file but the T4 upgrade files (`.kairyn/manifest.json`, `plugin/release-hashes.json`, `plugin/harness/.harness/workflows/afk-run.md`): finding F2 | 0 | - |
| commits | pass: no feat commit changes a test | 0 | - |
| sessions | pass: no `Manual` test plan row | 0 | - |
| evals | skipped: `build`, `gates`, `review` depend on `afk.py`. The coordinator skipped them: their fixtures have no origin remote, so they run only the R7 and R10 path, which is unchanged. A 10-run set is about $9, over the $5 cap. | - | - |
| testing | pass: `uv run pytest`, 1014 passed | 0 | - |
| contract | pass: `claude plugin validate plugin` | 0 | - |
| accessibility, performance, observability, security | not set | - | - |
