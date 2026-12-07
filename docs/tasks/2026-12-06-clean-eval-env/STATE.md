---
task: 2026-12-06-clean-eval-env
title: "Clean eval sessions, pinned effort and recorded model ID"
stage: build
status: blocked
stages:
  grill: done
  requirements: done   # pending | in-progress | done
  design: done
  build: in-progress
  gates: pending
  review: pending
created: 2026-12-06T23:49:14Z
updated: 2026-12-07T05:43:25Z
---

# Log

Newest entry last. One entry per stage run or notable event.

- 2026-12-06T23:49:14Z [requirements] Task created. Idea: docs/backlog/20261206085742-clean-eval-env.md.
- 2026-12-06T23:50:08Z [requirements] Second idea in this task: Idea: docs/backlog/20261206082858-pin-effort-and-model-id.md. Combined so one re-baseline eval run covers both.
- 2026-12-06T23:50:08Z [grill] Owner grill answers (2026-12-07) recorded as D1 to D8 in CONCEPT.md. Concept approved by Jayson De los Reyes via the coordinator.
- 2026-12-06T23:50:08Z [requirements] REQUIREMENTS.md written: R1 to R9, A1 to A5. Blocked: waits for the owner's approval.
- 2026-12-07T00:16:27Z [requirements] Approved by Jayson De los Reyes via the coordinator, A1-A4 confirmed. K1 changed to R10: respect a project's own effortLevel.
- 2026-12-07T00:18:42Z [design] DESIGN.md written: option A, T1 to T5, AC1 to AC11. Re-baseline estimate $129-$171. Blocked: waits for the owner's approval.
- 2026-12-07T00:20:07Z [design] Approved by Jayson De los Reyes via the coordinator: option A; re-baseline every eval but product and design, 10 runs, cap $105. T6 added for the version bump, release hashes, backlog status and the re-baseline. Next: build.
- 2026-12-07T00:24:43Z [build] Build started.
- 2026-12-07T00:47:45Z [build] Blocked: T2: no feat(T2) commit. Session said:  milestones test should expect the `--model` that comes from `claude_cmd`.

Tell me which way to go and I'll finish `feat(T2)`. The code changes are uncommitted in the working tree: `evals/clean.py`, `evals/promptfoo/provider.py`, `evals/runner.py`, `evals/afk_fixtures.py` and `evals/afk_claude.py`.
- 2026-12-07T00:48:26Z [build] Resumed after a block.
- 2026-12-07T00:48:26Z [build] Build started.
- 2026-12-07T01:06:12Z [build] Blocked: T2: no feat(T2) commit. Session said: sion also found.

**Uncommitted code:** the T2 code is uncommitted in the working tree, in `evals/clean.py`, `evals/promptfoo/provider.py`, `evals/runner.py`, `evals/afk_fixtures.py` and `evals/afk_claude.py`. After that milestones test is updated, rerun `uv run pytest` before committing `feat(T2)`.
- 2026-12-07T01:11:17Z [build] Resumed after a block.
- 2026-12-07T01:11:17Z [build] Build started.
- 2026-12-07T02:11:17Z [build] Blocked: limit stage_minutes 60 reached in build. Last failed command: `uv run pytest tests/test_afk.py` exit 1 at the red check: Using CPython 3.14.7 Creating virtual environment at: .venv Installed 6 packages in 5ms
- 2026-12-07T02:11:20Z [build] Blocked: git push failed:  behind hint: its remote counterpart. If you want to integrate the remote changes, hint: use 'git pull' before pushing again. hint: See the 'Note about fast-forwards' in 'git push --help' for details.
- 2026-12-07T02:11:43Z [build] Resumed after a block.
- 2026-12-07T02:12:07Z [build] Build started.
- 2026-12-07T03:12:07Z [build] Blocked: limit stage_minutes 60 reached in build. Last failed command: `uv run pytest` at the red check
- 2026-12-07T03:12:37Z [build] Resumed after a block.
- 2026-12-07T03:12:37Z [build] Build started.
- 2026-12-07T04:05:43Z [build] Blocked: the reviewer still objects after the fix round: AC11 (R1-R10) still has no evidence after the fix round. Nothing in the task folder shows an eval re-baseline at 10 runs: there is no `summary.md` and no run id. `BUILD.md` records T6 only as commits e9c5369 and 50986d7, so nothing shows `claude-opus-5-5` and `medium`.; `tests/test_version_bump.py` changed, and `DESIGN.md` still doesn't name it. `test_this_branch_bumps_the_version_when_plugin_changed` was added in e9c5369, and the fix round didn't add the file to T6's file list.; `tests/test_milestones.py` changed (7 lines), and `DESIGN.md` still doesn't name it in any task's file list. T2 needed the change, as `STATE.md` records, but the fix round didn't add the file to the design.
- 2026-12-07T04:59:01Z [build] Review finding fixed test-first: run_product_setup used os.environ (owner PATH); d5b646c (red), 90aa836 (green). DESIGN.md now names tests/test_milestones.py and tests/test_version_bump.py.
- 2026-12-07T04:59:01Z [build] Re-baseline (owner: all evals but product and design, 10 runs, cap $105), `uv run python evals/bg.py start --all-evals`. Run 20261207T041124Z: backlog, check, gates, idea, init, milestones, retro, review, tasks, triage, upgrade PASS, $20.84. Run 20261207T042932Z: build, close, grill, model-routing PASS; requirements FAIL quality only: no_invention mean 3.90 < 4 (nine runs 4, one 3; judge: R4 cites A3, A4 for relative paths, two Out items with no source); every other requirements metric 10/10. $36.54. Total $57.38. Every summary.md cost line names the model IDs (claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5) and effort medium. Not re-baselined by the owner's choice: product, design. Failing evals are reported, not fixed (owner).
- 2026-12-07T04:59:07Z [build] Resumed after a block.
- 2026-12-07T04:59:07Z [build] Build started.
- 2026-12-07T05:43:25Z [build] Blocked: the reviewer still objects after the fix round: `.harness/workflows/afk-run.md` still loses facts that T5's scope (efforts, clean sessions, summary fields) doesn't cover, and no requirement asks for that. Shown by `git diff main -- .harness/workflows/`. Some cuts change what the doc says. The stop list dropped "with no approval" from "a changed path that matches an approval glob", which now reads as if an approved path still stops the run. The `evals_gate.py` line changed "per eval on a changed file" to "per changed eval", which names a different trigger. Other cuts: "not the agent's words"; "after its gate command passes" for `checks:`; "git and Claude hooks" became "hooks"; "and logs why" in `STATE.md`; "where the branch and diff start"; "waits for the new head's checks to pass" became "waits for the new head's checks"; "(`# noqa`)" as the `escape_hatches:` example. No test guards any of these.; `.harness/workflows/testing-and-evals.md` still cuts facts outside T5's scope. Shown by the same `git diff main -- .harness/workflows/`. Dropped: the rule "List every plugin file an eval uses in `# depends:`"; "Stub tests passed, but one real reviewer run found three defects"; "A session records its last turn only"; "or the agent cannot find it" after `harness_docs.py --write`; the `report.py` judge example; "evidence" from what `/run-evals` returns; "or rename" in "When you move or rename an eval test, run its new file once"; and `plugin/stages/_template.md` from the `# depends:` example. No requirement or task asks for these cuts, and no test guards them.; `.harness/workflows/afk-run.md:22` gets R10 backwards. It says a project `effortLevel` "applies when a run has no `--effort`". The code works the other way round. I read `plugin/scripts/afk.py` lines 491-493 with the Grep tool: afk.py adds `--effort` only when `project_effort` returns None. The shell check `grep -n "if level is None" plugin/scripts/afk.py` needed approval and did not run. The Grep tool also shows `tests/test_afk.py:1043` asserts only `` `effortLevel`[^\n]*no `--effort` ``. That regex matches the wrong sentence, so `test_afk_run_doc_names_efforts` doesn't check the R10 rule it claims to cover.; `.harness/workflows/testing-and-evals.md` says an eval session's PATH is "system dirs plus only `claude`" (seen in `git diff main -- .harness/workflows/`). R1 and `clean_env(extra_bins=...)` in `evals/clean.py` also keep a scenario's fake-tool folder, such as the product scenario's `uv` and `agent-reach`. No doc test checks this.
