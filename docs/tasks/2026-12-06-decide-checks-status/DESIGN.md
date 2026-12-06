---
task: 2026-12-06-decide-checks-status
stage: design
summary: "Option A: an ALLOWED table in backlog.py; decide checks the idea's status before any other check and prints one FAIL: line."
---

# Design: backlog.py decide checks the current status

## Approach
Option A. `plugin/scripts/backlog.py` gets a table next to `DECISIONS`:
`ALLOWED = {"inbox": ("keep", "park", "drop"), "triaged": ("keep", "park", "drop"), "parked": ("renew", "keep", "drop")}` (D1, D5).

`decide` reads the idea before the flag checks. The order becomes: owner, idea file, `--reason`, front matter, status, then the `--by`, `--effort` and `--impact` checks. So a refused decision fails on the status first, and the owner does not add flags for a decision that cannot run (A4).

If `a.decision` is not in `ALLOWED.get(status, ())`, decide calls `fail(...)` and returns 1 before any write (R3). The line is (R4):
- `FAIL: docs/backlog/<file> has status 'parked'; it allows renew, keep or drop; nothing changed`
- `FAIL: docs/backlog/<file> has status 'committed'; it allows no decision; nothing changed`
- An empty status prints `has no status` (A3).

No new argument (R5). The module docstring states the rule (A1). The task changes no other subcommand, no stage file and no skill.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | `ALLOWED` table and one check in `decide`; docstring line. | About 10 lines of code, about 40 lines of tests, a patch version bump. | Low. Existing decide tests use allowed pairs only. |
| B | A, plus a triage step in `BACKLOG.md` that lists the allowed decisions per status. | A, plus a `triage` eval run (paid). | D4 rules out evals; the `FAIL:` line already tells the owner. |
| C | One status table for `decide` and `commit` (commit allows only triaged). | A, plus a `commit` refactor and its message change. | Changes a `FAIL:` line that tests and evals already check, outside the scope. |

## Tasks
- T1: Tracer bullet: `ALLOWED`, the reordered checks, the `FAIL:` line, the docstring, and the tests for every status and decision pair. Files: `plugin/scripts/backlog.py`, `tests/test_backlog.py`. Done: `uv run pytest tests/test_backlog.py tests/test_python39.py` exits 0.
- T2: Version 0.25.4, release hashes, this repo's manifest. Files: `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `.kairyn/.base/`. after: T1. Done: `uv run pytest` exits 0 and `claude plugin validate plugin` exits 0.

Evals: no eval runs (D4). The evals gate (`scripts/evals_gate.py`) lists each eval that depends on `backlog.py`, `plugin/scripts/*` or `release-hashes.json`: `check`, `close`, `grill`, `idea`, `init`, `product`, `requirements`, `triage`, `upgrade`. They stay not run by the owner's choice, as in PR #94, and the review names them. Before any paid run, ask the owner with its cost.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 keep, park, drop on inbox and triaged pass | T1 | `test_backlog.py`: parametrized over 2 statuses x 3 decisions; exit 0 and the expected status |
| AC2 renew, keep, drop on parked pass | T1 | `test_backlog.py`: parametrized over 3 decisions; exit 0 and the expected status |
| AC3 each refused pair: exit 1, one `FAIL:` line, no file change | T1 | `test_backlog.py`: parametrized over the 11 refused pairs, flags given so only the status refuses; idea file and `README.md` bytes equal before and after |
| AC4 `FAIL:` line names path, status, allowed decisions | T1 | same test: line has the path, `'<status>'`, and `renew, keep or drop` or `no decision` |
| AC5 no override flag | T1 | `test_backlog.py`: `decide --help` options are exactly `--root`, `--reason`, `--by`, `--effort`, `--impact` (and `-h`) |
| AC6 `uv run pytest` passes | T2 | `uv run pytest` |

Approval: Jayson De los Reyes, 2026-12-06T08:35:29Z, "Design approved by the owner (option A), via the coordinator, 2026-12-06"
