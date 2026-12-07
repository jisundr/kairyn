---
task: 2026-12-06-flaky-test-not-green
stage: review
summary: "Each criterion has a passing test in tests/test_afk.py; no finding needs a fix; dependent evals not run by the owner's choice."
---

# Review: A test that passes only on re-run is flaky, not green

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 0 then 1 blocks as flaky, in order | `test_flaky_green_check_blocks_with_both_exit_codes[codes0-0-1]` |
| AC2 1 then 0 blocks as flaky | `test_flaky_green_check_blocks_with_both_exit_codes[codes1-1-0]`; 1 then 2 (A2): `[codes2-1-2]` |
| AC3 1 and 1 blocks as before | `test_flaky_same_failure_twice_is_a_plain_failure` |
| AC4 red-green, two green runs | `test_flaky_check_runs_the_green_check_twice` (3 runs logged); `test_slice1_red_green` unchanged |
| AC5 no BUILD.md row after flaky | the AC1 test: no `\| T1 \|` row |
| AC6 `uv run pytest` | GATES.md: 1159 passed |

## Gates
accessibility, performance, observability and security: not set. evals: not run, owner's choice. The gate lists `build`, `gates` and `review` (they depend on `afk.py`), `check` and `init` (`plugin/scripts/*`) and `upgrade` (`plugin/release-hashes.json`). Only `build` reaches the green check, and its fixture's done command is a plain unittest run, so the second run gives the same code.

## Risky files
- `plugin/scripts/afk.py`: each AFK slice now runs its done command one more time, in a second new checkout. A slow suite takes about two times as long at the green check (A5).

## Findings
- F1 (open, not in scope): after a flaky block, a resume runs the red check again at the test commit. A flaky test can exit 0 there, and the run then asks for a new test commit. This was so before the change.
- F2 (open, nit, accepted): the consumer copy `plugin/harness/.harness/workflows/afk-run.md` (799/800 tokens) does not say the green check runs two times. The block reason says "flaky" and gives both codes, so a user can act on it.

Decision: pending
