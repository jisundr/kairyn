---
task: 2026-11-30-commit-idea-before-close
stage: review
summary: "All 8 criteria have pytest evidence; close eval 40/40 ($6.28); other dependent evals not run by the owner's choice."
---

# Review: Close keeps an idea that was never committed

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 STATE.md names a triaged idea; approval commits it, [commit] line, no README row | `test_sync_commits_the_idea_state_names` |
| AC2 inbox and parked ideas, by link or slug, commit the same way | `test_sync_commits_a_linked_or_same_slug_idea` (4 cases) |
| AC3 committed or dropped idea byte-for-byte; no idea or pending approval, no change | `test_sync_leaves_a_committed_or_dropped_idea_byte_for_byte`, `test_sync_changes_nothing_before_approval_or_with_no_idea`, `test_sync_twice_commits_once` |
| AC4 close keeps a matching triaged idea and prints one UNCOMMITTED line | `test_close_keeps_and_warns_on_an_uncommitted_slug_idea` (3 statuses), `test_close_warns_on_an_uncommitted_idea_state_names` |
| AC5 close still deletes a committed idea, no UNCOMMITTED line | `test_close_deletes_a_committed_idea_named_by_slug`, `test_close_prints_no_uncommitted_for_unrelated_ideas` |
| AC6 CLOSE.md names the line | `test_close_stage_reports_uncommitted_lines` (both copies) |
| AC7 a plugin/scripts script run by a hook | `test_hooks_json_runs_backlog_hook_at_stop`, `test_hook_commits_the_source_idea`, `test_hook_never_fails_the_turn_and_skips_an_active_stop_hook`, `test_hook_exits_0_on_a_broken_repo` |
| AC8 uv run pytest passes | 1013 passed (GATES.md) |

## Gates
- evals: `close` ran at 10 runs: 4/4 scenarios 10/10, $6.28 (run 20261130T133046Z). No close scenario has an uncommitted idea; pytest covers that path. Not run by the owner's choice (cost): `build`, `check`, `design`, `gates`, `grill`, `idea`, `init`, `milestones`, `product`, `requirements`, `retro`, `review`, `tasks`, `triage`, `upgrade`. `scripts/evals_gate.py` lists them: they depend on `backlog.py`, `hooks.json`, the shipped `task-lifecycle.md` or `release-hashes.json`.
- accessibility, performance, observability, security: not set.

## Risky files
- `plugin/hooks/hooks.json`: the Stop hook runs in every session of every consumer repo. `backlog.py hook` catches every error and exits 0.
- `plugin/scripts/backlog.py`: `sync` writes idea files with no user turn. It changes only inbox, triaged or parked ideas of a task with an approved `REQUIREMENTS.md`.

## Findings
- F1 (accepted): a new idea captured with the slug of a live task whose requirements are approved is committed by the next Stop. Close matches the same way, so the two stay consistent.
- F2 (fixed): `close.py` now imports `backlog.py`; `evals/promptfoo/close.yaml` depends on it.

Decision: pending
