---
title: AFK run
summary: "How /kairyn:build runs build, gates and review with no user turns, where it stops, and how to resume, approve and merge."
read_when: "running /kairyn:build or /kairyn:review, or editing afk.yml"
load: on-demand
---

# AFK run

After you approve `DESIGN.md`, `/kairyn:build <task>` runs `afk.py` in a worktree on `kairyn/<task>`, no user turns. Exit codes decide each step, not what the agent says.

## Set up `.kairyn/afk.yml` first
- `gates:` in order, security last. Exit 0 passes. An empty command is `not set`: never a pass. The `testing` gate needs a command.
- `checks:` an optional AI check per gate, for what no command can judge. It runs after its gate command passes.
- `limits:` cost caps per stage and run, and minutes per stage.
- `approval:` glob patterns for high-risk paths, such as `**/migrations/**`.
- `escape_hatches:` regex patterns for added lines that turn off a check, such as `# noqa`.

## What the run does
1. Readiness: `testing` has a command (`security` too, for a security need); set gates pass on the base, nothing uncommitted; no Test plan line diffs a bare `main` (use `origin/main`).
2. Build, per slice `T<n>` in `after:` order: a tests part on Opus makes a `test(T<n>)` commit where the done command fails; then a code part on Sonnet makes a `feat(T<n>)` commit where it passes.
3. A read-only reviewer (Opus) reads the diff and the flags (edited tests, escape hatches); one fix round (Sonnet).
4. Push and one pull request, given an `origin` remote and `gh`.
5. Gates, then a `REVIEW.md` session. `REVIEW.md` goes on the pull request.

## Review gates
Before `gates:`, afk.py checks the code commits after the base:
- `design`: `DESIGN.md` names each changed file (a backticked path, `dir/` or glob) and each new hook event; no Test plan line diffs a bare `main`.
- `commits`: a `feat` commit changes no test or fixture. A later test edit is a `test(...)` commit where `testing` fails.
- `sessions`: a person runs each `Manual` test plan row and adds `Run AC<n>: <who>, <time>, "<what it showed>"` to a task file but `DESIGN.md`.
- `evals`: runs `evals: command:` (env `KAIRYN_BASE`) when a changed file matches `evals: paths:`. No command: a note.

This repo's command `scripts/evals_gate.py` wants a pass at the current hash for each eval on a changed file: run `/run-evals`, then resume.

## Where it stops
Each stop sets `status: blocked` and logs why in `STATE.md`:
- a failed check, a finding left after the fix round, or a limit;
- a slice marked `(approval)`, or a changed path that matches `approval:` with no approval;
- the merge decision, the one planned stop.

Fix the cause on `kairyn/<task>`, then run `/kairyn:build <task>` again: it resumes at `stage:`, not at a pending merge decision. An uncommitted task folder is committed to `kairyn/<task>`. Keep the main checkout off that branch, or the run prints `BLOCKED:`.

## Approve
- A slice: `/kairyn:build <task> approve T<n> "<words>"`.
- The merge: read the diff and `REVIEW.md`, then `/kairyn:review <task> approve "<words>"` or `reject "<reason>"`. Approve pushes, waits for each check on the new head to pass, then merges with a merge commit. A failed check blocks. Approve again retries a failed merge.

## Code in a child repo
A home repo holds the tasks; a child repo holds the code. List each child under `repos:` in `.kairyn/afk.yml`, with `path:` and its own `gates:`. Design writes `repo: <name>` in the task's `STATE.md`.
- Task files stay on the home `kairyn/<task>` branch; the code goes on `kairyn/<task>` in a child worktree.
- Sessions run in the child worktree, `--add-dir` the home one. Gates and readiness use the child `gates:`.
- Each repo gets its own pull request. `REVIEW.md` goes on the child's.
- Approve merges the child, then the home. If the child has no remote or its merge fails, the run blocks; the home stays unmerged. A retry skips a merged child.
- One child repo per task. With no `repo:` line, the task runs in the home repo.
