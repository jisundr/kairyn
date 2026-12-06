---
task: 2026-12-06-grill-eval-accepts-early-restatement
stage: build
summary: "Red and green evidence for each T<n>, written by afk.py."
---

# Build

`afk.py` writes one row per `T<n>`: the test commit and its exit (not 0), the feat commit and its exit (0).

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | eac4ba5 | 1 | 5fca97e | 0 |
| T2 | c64900a | 1 | 20d8433 | 0 |
| T3 | 71f32b9 | 1 | 4170246 | 0 |
| T4 | b859be0 | 1 | 3c66ace | 0 |

## Flags
- None

## Review
- Review 1: The last acceptance criterion (R1–R8: "`grill.yaml` at 10 runs passes every gate for under $10 in `summary.md`") has no evidence. The diff and the task folder (BUILD.md, STATE.md) show no grill eval run and quote no `summary.md`. Only the pytest half has a red/green record.; The diff changes more of `.harness/workflows/testing-and-evals.md` than DESIGN.md T4 asks for. T4 asks only for a note on the restatement rule "if the budget allows". The diff also rewords and cuts lines that have nothing to do with it, and drops facts: `npx`, `(evals/bg.py)`, "old passes are keyed by eval name" and "it imports `tests/helpers.py`". If these were cut to make room under the budget, DESIGN.md does not say so.
- Review 2, after the fix round: The last acceptance criterion (R1–R8: "`grill.yaml` at 10 runs passes every gate for under $10 in `summary.md`") still has no evidence after the fix round. BUILD.md and STATE.md quote no run or `summary.md`. No `summary.md` in this worktree or in the main checkout's `evals/results/` names `restates_answers`, so the grill eval at 10 runs was never run. The R4 neutral reply, the R5 approval window and the R7 clean PATH have not been checked in a real `claude` session, and the "under $10" part is unproven.
