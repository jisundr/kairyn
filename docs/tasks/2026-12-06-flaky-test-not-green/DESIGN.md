---
task: 2026-12-06-flaky-test-not-green
stage: design
summary: "Option A: afk.py build calls run_at two times at the green check and blocks as flaky when the exit codes differ."
---

# Design: A test that passes only on re-run is flaky, not green

## Approach
Option A. In `Afk.build` in `plugin/scripts/afk.py`, the green check calls `run_at(feat, t.done, ...)` two times, with the labels "at the green check, run 1" and "run 2" (R1). Each call makes a new detached checkout of the feat commit, so the second run does not see files from the first run (K2).

Then, in this order:
- The two codes differ: `Blocked("<T>: flaky: green check exited <first>, then <second> at <feat>")` (R2). No BUILD.md row is written (R5).
- The first code is not 0: `Blocked("<T>: green check exited <code> at <feat>")`, as now (R3).
- Else the row is written with green `0`, as now (R4).

The module docstring and `.harness/workflows/afk-run.md` step 2 say that the green check runs two times and that a difference blocks as flaky (A4). The version goes to 0.26.2, because CI `version-bump` fails a change to `plugin/` without one. Close adds the `CHANGELOG.md` line.

Evals: no stage file changes (D2). The `build`, `gates` and `review` evals depend on `afk.py`, so the evals gate lists them. Only `build` runs the green check. Its fixture's done command (`python3 -m unittest test_lines`) is deterministic, so a second run gives the same code: the eval does not behave differently. Plan: leave the three evals not run, as on PR #98. If the owner wants `build` run anyway: 10 runs, $4.67 at the last summary (20261123T221940Z).

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | Two `run_at` calls, each in a new checkout. | About 15 lines in afk.py, 4 tests. A second checkout per slice. | A test that is flaky only when run in the same tree is not caught. |
| B | One checkout, the command runs two times in it. | A `times` parameter on `run_at`. | Files from the first run can change the second run (K2). |
| C | Run N times (N in afk.yml). | A, plus an afk.yml key and its template and docs. | More than the request asks for. |

## Tasks
- T1: Tracer bullet: the green check runs two times and blocks as flaky when the codes differ; same non-zero code blocks as now; both 0 writes the row. Files: `plugin/scripts/afk.py`, `tests/test_afk.py`, `.harness/workflows/afk-run.md`. Done: `uv run pytest tests/test_afk.py` exits 0.
- T2: Version 0.26.2, release hashes, this repo's manifest. Files: `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `.kairyn/.base/`. after: T1. Done: `uv run pytest` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 0 then 1 blocks as flaky, in order | T1 | `test_afk.py`: DESIGN.md done command reads its exit codes from a counter file outside the repo (red 1, then 0, 1); STATE.md has `T1: flaky: green check exited 0, then 1` |
| AC2 1 then 0 blocks as flaky | T1 | same, codes 1, 1, 0: `exited 1, then 0` |
| AC3 1 and 1 blocks as now | T1 | same, codes 1, 1, 1: `green check exited 1`, no "flaky" |
| AC4 red-green still passes, two green runs | T1 | done command appends to a log outside the repo: 3 lines (red, green, green); the T1 row has green `0` |
| AC5 no BUILD.md row after flaky | T1 | AC1 test: BUILD.md has no `\| T1 \|` row |
| AC6 `uv run pytest` passes | T2 | `uv run pytest` |

Approval: Jayson De los Reyes, 2026-12-06T23:54:09Z, "Design option A approved; leave the build, gates and review evals not run, as on PR #98 (owner, via the coordinator, 2026-12-07)"
