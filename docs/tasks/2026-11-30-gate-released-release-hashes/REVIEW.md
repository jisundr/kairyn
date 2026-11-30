---
task: 2026-11-30-gate-released-release-hashes
stage: review
summary: "Each criterion has a passing test or CI evidence; two findings fixed; no finding open."
---

# Review: Gate changes to a released entry of release-hashes.json

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 A hash added to a released entry fails | `test_released_changes_finds_an_added_hash`, `test_base_hashes_reads_the_merge_base`. By hand: a hash added to 0.21.3 failed `test_no_released_entry_changed` with `0.21.3: .harness/README.md hash added fff...`. |
| AC2 A path or a whole entry removed fails | `test_released_changes_finds_a_removed_path_and_a_removed_version`, `test_released_changes_finds_a_removed_hash_and_an_added_path` |
| AC3 The message has the version and the path | The same tests assert the full lines. |
| AC4 An unreleased version changes freely | `test_released_changes_ignores_a_new_version`; 0.2.0 in `test_base_hashes_reads_the_merge_base` |
| AC5 A missing ref skips and names it | `test_base_hashes_is_none_without_the_ref`, `test_base_hashes_is_none_when_the_merge_base_has_no_file`; the skip reason names `origin/main` |
| AC6 The gate runs and passes on this branch | `uv run pytest tests/test_release_hashes.py -rs`: 20 passed, no skip |
| AC7 The gate runs in CI, not skips | `test_ci_tests_job_checks_out_full_history`; PR #91 run 46428185547: in both `tests` jobs `tests/test_release_hashes.py ..ss................`, the gate test (last) passed. The `ss` are the two 0.1.0 commit tests: those commits are not in the history even with `fetch-depth: 0`. |
| AC8 Under 2 s | `--durations=3`: the slowest new test takes 0.12 s; the whole file 1.94 s |

## Gates
accessibility, performance, observability and security: not set. No gate failed.

## Risky files
- `.github/workflows/ci.yml`: if `origin/main` is missing after checkout, the gate skips in CI and protects nothing.
- `scripts/release_hashes.py`: `base_hashes` returns `None` on any git error, so a wrong ref also skips, not fails.

## Findings
- F1 (fixed): `tests/test_github_files.py` changed but `DESIGN.md` did not name it. T2 now names it.
- F2 (fixed, f72df60): the first test commit added a second `# noqa: E402` import line. It is now one import line.

Run AC7: Claude (worker), 2026-11-30T13:35:47Z, "PR #91 CI tests jobs on ubuntu and macos: test_no_released_entry_changed passed, not skipped"

Decision: pending
