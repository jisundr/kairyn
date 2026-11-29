---
task: 2026-11-29-retro
stage: retro
summary: "23 learnings: 4 moves (upgrade.md, pull-request.md, _slices.md), 7 drops, 12 backlog ideas, 0 kept."
---

# Retro: 2026-11-29

learnings.md before: 985/1000. After approval: about 10/1000 (guess: the header only).

| Entry | Action | Home or path | Text or reason |
|---|---|---|---|
| L1 | move | `.harness/workflows/upgrade.md` | After a version bump, run `python3 plugin/scripts/upgrade.py --root .` in this repo. `tests/test_dev_harness.py` fails until `.kairyn/manifest.json` has the new version. |
| L2 | drop | `.harness/workflows/task-lifecycle.md` | It says `close` writes the `CHANGELOG.md` line after the merge. |
| L3 | backlog | `.harness/workflows/testing-and-evals.md` | OVER 33 |
| L4 | backlog | `.harness/workflows/running-stages.md` | KAIRYN-OWNED |
| L5 | backlog | `evals/promptfoo/` | test: the multi-turn grill eval must accept an early restatement |
| L6 | backlog | a gate | lint rule or gate on `git diff main` in Test plan commands |
| L7 | move | `.kairyn/stages/_slices.md` | A `Manual:` row must be runnable before merge: the sessions gate wants a `Run AC<n>:` line. A check that only close can make is not `Manual:`. |
| L8 | backlog | `.harness/workflows/afk-run.md` | KAIRYN-OWNED |
| L9 | backlog | `.harness/workflows/afk-run.md` | KAIRYN-OWNED |
| L10 | backlog | `.kairyn/stages/BACKLOG.md` | OVER 36 |
| L11 | move | `.harness/workflows/pull-request.md` | A clone without `scripts/merge_learnings.py --install` gets a conflict on `learnings.md`: keep both sides' new lines, and drop the lines a retro removed. |
| L12 | backlog | a contract gate check | gate on changes to a released entry of `plugin/release-hashes.json` |
| L13 | backlog | `.harness/workflows/afk-run.md` | KAIRYN-OWNED |
| L14 | backlog | `.harness/workflows/testing-and-evals.md` | OVER 33 |
| L15 | move | `.kairyn/stages/_slices.md` | Name in Tasks each non-code file the earlier stages change, such as the idea file grill edits, or a fix round reverts it as unplanned. |
| L16 | drop | `docs/adr/0031-task-list-sync-through-a-stop-hook.md` | Stale: the owner dropped the status line (D10); ADR 0031 records why. |
| L17 | drop | `plugin/scripts/afk.py` | Its docstring says STATE.md in the worktree is the truth; `tasklist.py` reads it there. |
| L18 | drop | `docs/adr/0031-task-list-sync-through-a-stop-hook.md` | Stale: no setting runs a plugin script now that the status line is gone. |
| L19 | drop | `scripts/evals_gate.py` | The evals gate already fails a change with no eval pass at the current hash. |
| L20 | drop | `tests/test_tasklist.py` | `test_the_watcher_waits_for_a_resumed_run_to_start` holds the rule. |
| L21 | backlog | a gate | gate: a Python 3.9 criterion runs on 3.9, not only as an import |
| L22 | backlog | a script | script the approval write, so it replaces only the last `Approval: pending` line |
| L23 | drop | `plugin/scripts/afk.py` | Stale: the design gate checks each changed file, and DESIGN.md named `README.md`. |

Approval: pending
