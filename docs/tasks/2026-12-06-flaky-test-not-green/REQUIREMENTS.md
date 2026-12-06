---
task: 2026-12-06-flaky-test-not-green
stage: requirements
summary: "afk.py runs each slice's green check twice and blocks as flaky, with both exit codes, when the two results differ."
---

# Requirements: A test that passes only on re-run is flaky, not green

## Problem statement
The build stage allows 3 attempts, and afk.py runs a slice's done command once at the green check. A flaky test can fail, then pass on a re-run, and the slice is recorded green. The owner wants the script to catch this: a test that passes only on re-run is flaky, not green.

## Scope
In: the green check in `afk.py build` runs the done command two times and compares the exit codes. (D1)
In: pytest tests for the new check, with the claude stub. (D3)
In: the `afk.py` docstring and `.harness/workflows/afk-run.md` say the green check runs two times. (A4)
Out: new words in BUILD.md or GATES.md (stage files, plugin or repo copy), and a paid eval. (D2)
Out: two runs at the red check, at the check after the fix round, at readiness and at the gates. (A1)
Out: a retry or quarantine of the flaky test. The run only stops. (D1)

## Requirements
- R1: When afk.py runs the green check of a slice, it shall run the done command two times at the `feat(T<n>)` commit. (D1)
- R2: If the two exit codes of the green check are different, afk.py shall block the run with a reason that has the word "flaky", the slice, the commit and the two exit codes in run order. (D1)
- R3: If the two exit codes are the same and not 0, afk.py shall block the run as it does now: "green check exited <code>". (D1, A2)
- R4: When both runs of the green check exit 0, afk.py shall write the slice row in BUILD.md as it does now, with green `0`. (D1, A3)
- R5: When afk.py blocks a run as flaky, it shall not write a BUILD.md row for the slice, so a resume does not take the slice as green. (D1)

## Non-functional needs
- Accessibility: not applicable: no user interface.
- Performance: the green check takes about two times as long. The existing `stage_minutes` limit still applies. (A5)
- Security: not applicable: no new input, secret or permission.
- Observability: the block reason in `STATE.md` (R2) is the record. (D1)

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | Only the green check runs two times. The red check, the fix-round check, readiness and the gates stay at one run. | owner |
| A2 | assumption | "Results differ" means the exit codes differ. Two runs that both fail with the same code are a plain failure, not flaky. Two different non-zero codes (for example 1, then 2) are flaky. | owner |
| A3 | assumption | The BUILD.md table keeps its columns. The green column shows `0` only when both runs exit 0. | owner |
| A4 | assumption | The workflow rule in CLAUDE.md asks for the `.harness` doc change in the same commit. | design |
| A5 | assumption | Two runs of each done command fit in the existing time and cost limits. | owner |
| K1 | risk | A flaky test that passes two times in a row still passes. Two runs catch only some flakiness. | owner |
| K2 | risk | The second run can see files that the first run left. This can make a stable test look flaky. | design |

## Acceptance criteria
- [ ] A pytest runs `afk.py run` with a done command that exits 0, then 1: the run blocks, and `STATE.md` has "flaky", T1 and the exit codes 0 and 1 in that order. (R1, R2)
- [ ] A pytest with a done command that exits 1, then 0 blocks as flaky with 1 and 0. (R2)
- [ ] A pytest with a done command that exits 1 at each run blocks with "green check exited 1" and without "flaky". (R3)
- [ ] The existing red-green pytest still passes, and its done command ran two times at the feat commit. (R1, R4)
- [ ] After a flaky block, BUILD.md has no row for the slice. (R5)
- [ ] `uv run pytest` passes. (R1-R5)

## Open questions and answers
- Q1: Which runs does the rule cover? A: The green done command (Jayson De los Reyes, via the coordinator, 2026-12-07). Other checks: A1, confirmed.

Approval: Jayson De los Reyes, 2026-12-06T23:53:04Z, "Requirements approved as written, with assumptions A1, A2, A3 and A5 confirmed (owner, via the coordinator, 2026-12-07)"
