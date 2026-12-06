---
task: 2026-12-06-decide-checks-status
stage: review
summary: "All 6 criteria have pytest evidence; no evals run, by the owner's choice (D4)."
---

# Review: backlog.py decide checks the current status

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 keep, park, drop on inbox and triaged pass | `test_decide_allows_a_decision_the_status_allows` (6 cases) |
| AC2 renew, keep, drop on parked pass | `test_decide_allows_a_decision_the_status_allows` (3 cases) |
| AC3 each refused pair: exit 1, one `FAIL:` line, idea and README.md byte for byte | `test_decide_refuses_a_decision_the_status_does_not_allow` (11 cases), `test_decide_refuses_on_status_before_asking_for_flags`, `test_decide_refuses_an_idea_with_no_status` |
| AC4 `FAIL:` line names path, status, allowed decisions | same 11 cases: path, `status '<s>'`, `it allows ...` or `it allows no decision` |
| AC5 no override flag | `test_decide_has_no_override_flag` |
| AC6 uv run pytest passes | 1072 passed (GATES.md) |

## Gates
- evals: none run, by the owner's choice (D4, script-only change). `scripts/evals_gate.py` lists `check`, `close`, `grill`, `idea`, `init`, `product`, `requirements`, `triage` and `upgrade`: they depend on `backlog.py`, `plugin/scripts/*` or `release-hashes.json`.
- The `triage` eval drops a stale parked idea and keeps an inbox idea. D5 allows both, so the change does not break its scenario.
- accessibility, performance, observability, security: not set.

## Risky files
- `plugin/scripts/backlog.py`: `decide` now refuses decisions it accepted before. The check runs before any write, and the existing decide tests still pass.

## Findings
- F1 (accepted): the status check now runs before the `--by`, `--effort` and `--impact` checks, so a refused decision names the status first (A4). A decision with a bad status and a missing flag prints only the status line.
- F2 (accepted): `BACKLOG.md` does not list the allowed decisions per status (A2, option B rejected). The `FAIL:` line tells the owner, and the stage already reports each `FAIL:` line.

Decision: pending
