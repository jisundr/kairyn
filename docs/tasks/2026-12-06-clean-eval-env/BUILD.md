---
task: 2026-12-06-clean-eval-env
stage: build
summary: "Red and green evidence for each T<n>, written by afk.py."
---

# Build

`afk.py` writes one row per `T<n>`: the test commit and its exit (not 0), the feat commit and its exit (0).

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | 903d922 | 1 | 3ce207c | 0 |
| T2 | cb9865f | 1 | 12c8560 | 0 |
| T3 | c741be0 | 1 | 03d622a | 0 |
| T4 | 1b39b6a | 1 | a013188 | 0 |
| T5 | 75bd550 | 1 | f11f290 | 0 |
| T6 | e9c5369 | 1 | 50986d7 | 0 |

## Flags
- escape hatch: `.harness/workflows/afk-run.md:17` `# noqa` in feat(T5)

## Review
- Review 1: AC11 (R1-R10) has no evidence. The re-baseline run of the evals at 10 runs hasn't been done: the task folder has no `summary.md` or run id, and `BUILD.md` records T6 only as commits e9c5369 and 50986d7. No `summary.md` exists yet to show `claude-opus-5-5` and `medium`.; `tests/test_version_bump.py` changed but `DESIGN.md` doesn't name it. The new test `test_this_branch_bumps_the_version_when_plugin_changed` was added in commit e9c5369, and T6's file list doesn't include it.; `tests/test_milestones.py` changed (7 lines) but `DESIGN.md` doesn't name it. It isn't in any task's file list. `STATE.md` says T2 needed this test to expect the `--model` that `claude_cmd` adds, but the design was never updated to include the file.; none on the `# noqa` flag at `.harness/workflows/afk-run.md:17`. It isn't an escape hatch: the doc line quotes `# noqa` as the example value for the `escape_hatches:` setting, so it doesn't turn off any check.
- Review 2, after the fix round: AC11 (R1-R10) still has no evidence after the fix round. Nothing in the task folder shows an eval re-baseline at 10 runs: there is no `summary.md` and no run id. `BUILD.md` records T6 only as commits e9c5369 and 50986d7, so nothing shows `claude-opus-5-5` and `medium`.; `tests/test_version_bump.py` changed, and `DESIGN.md` still doesn't name it. `test_this_branch_bumps_the_version_when_plugin_changed` was added in e9c5369, and the fix round didn't add the file to T6's file list.; `tests/test_milestones.py` changed (7 lines), and `DESIGN.md` still doesn't name it in any task's file list. T2 needed the change, as `STATE.md` records, but the fix round didn't add the file to the design.
