---
task: 2026-11-29-status-checklist
stage: review
summary: "AC1-AC9 have passing tests. AC10 has no eval run. AC11 is timed on 3.12, not 3.9. A resumed run can stop the watcher. R4 text is broken."
---

# Review: Show a live checklist of task status

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 newer task and `+1 more`; no open task gives no items | `test_the_open_task_with_the_latest_update_wins`, `test_other_open_tasks_give_one_more_item`, `test_no_open_task_gives_no_items`: pass |
| AC2 the AFK worktree copy wins | `test_the_afk_worktree_copy_wins`: pass |
| AC3 blocked design names `DESIGN.md` | `test_a_blocked_task_names_the_file_that_waits`: pass |
| AC4 T1 completed, T2 red, T3 pending and blocked | `test_slice_items_from_design_and_build`: pass |
| AC5 block once; no block on same, active or `off`; new session creates all | `test_a_changed_list_blocks_once_with_the_calls`, `test_a_change_gives_only_the_update`, `test_a_new_session_gets_the_whole_list`, `test_no_block_when_active_off_or_tools_not_on`: pass |
| AC6 broken `STATE.md` exits 0 | `test_no_kairyn_folder_or_bad_input_does_nothing`, `test_bad_files_give_fewer_items_and_no_traceback`: pass |
| AC7 `/kairyn:tasks` adds or keeps | `test_setup_adds_the_variable_and_keeps_other_keys`, `test_setup_creates_the_local_file`, `test_setup_changes_nothing_when_a_settings_file_sets_it`: pass. Evals `tasks_adds`, `tasks_keeps`: not run (F1) |
| AC8 hint only with `.kairyn/` and no variable | `test_hint_shows_the_user_one_line_when_the_variable_is_missing`: pass |
| AC9 watcher lines and end | `test_the_watcher_prints_one_line_per_change_and_ends_with_the_run`: pass. It does not test a resumed run (F2) |
| AC10 a session applies the calls | none: finding F1 |
| AC11 under 1 second on 20 tasks, `python3` 3.9 | `test_the_hook_ends_in_under_one_second_on_twenty_tasks` passes on the `uv` Python, not on 3.9. On 3.9, `test_every_script_imports` only imports the script (F3) |

I ran `uv run pytest tests/test_tasklist.py tests/test_python39.py tests/test_skills.py`: 82 passed. `GATES.md` gives `uv run pytest`: 946 passed.

## Gates
- evals: pending. No eval run for `tasks.yaml` exists (F1).
- accessibility, performance, observability, security: not set.
- `BUILD.md` has no flags and no reviewer findings. The owner built by hand on the pull request branch, not with `afk.py`. Thus `afk.py` did not make the red and green rows.

## Risky files
- `plugin/scripts/tasklist.py` (`hook`): it runs at each turn end in each consumer session with the tools on. Bad output or a block loop affects every turn of every user.
- `plugin/hooks/hooks.json`: a bad entry breaks the SessionStart and Stop hooks for all consumers.
- `plugin/skills/build/SKILL.md`: the watcher line controls when a `/kairyn:build` session wakes during a long AFK run.
- `evals/promptfoo/provider.py`: 103 new lines. A defect here makes AC10 pass or fail for the wrong reason.

## Findings
- F1: AC10 has no evidence. The `tasklist_sync` eval did not run. Thus K3 (a settings `env` entry turns the tools on, and the hook sees the variable) is not checked. Also, `syncs_task_list` checks only that each item has a `TaskCreate` subject. It does not check status or `blockedBy`, so "its task list matches the script's list" is only partly checked. Fixed: tasks 10/10 on each metric (run 20261129T084424Z); the evals gate passes.
- F2: The watcher can stop at once on a resumed run. The build skill starts `afk.py run` in the background, then starts `watch`. On a blocked run, `afk.py` sets `status: in-progress` only after its resume checks (`afk.py` line 998). If `watch` reads `STATE.md` first, it sees `blocked` and ends with no line. The session then gets no wakes for the full run. No test covers this. Fixed: cc805e4 (red test), 7451dd0 (fix).
- F3: AC11 has partial evidence. The timed test runs on the `uv` Python. On 3.9, the script is only imported, and the hook is not run or timed. Fixed: cc805e4 times the hook on Python 3.9.
- F4: `REQUIREMENTS.md` R4 is broken. It says "the file with `Approval: Jayson De los Reyes, 2026-11-29T08:08:48Z, …" where it must say `Approval: pending`. The approval step replaced each `Approval: pending` in the file, not only the last line. The code and its docstring use `Approval: pending`, which is correct. Fixed: R4 says `Approval: pending` again.
- F5: A change outside `DESIGN.md`: `README.md` changes three lines that do not name `/kairyn:tasks` (line 5 and the two lines on upgrade and build). They are probably cuts for the budget, but `DESIGN.md` T4 names only the `/kairyn:tasks` line. Fixed: DESIGN.md T4 names the three cuts.

Decision: pending
