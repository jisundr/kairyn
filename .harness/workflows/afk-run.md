---
title: AFK run
summary: "How /kairyn:build runs build, gates and review with no user turns, where it stops, and how to resume, approve and merge."
read_when: "running /kairyn:build or /kairyn:review, or editing afk.yml"
load: on-demand
---

# AFK run

After `DESIGN.md` is approved, `/kairyn:build <task>` runs `afk.py` in a worktree on `kairyn/<task>`, no user turns. Exit codes decide each step.

## Set up `.kairyn/afk.yml` first
- `gates:` in order, security last. Exit 0 passes. An empty command is `not set`, never a pass. The `testing` gate needs a command.
- `checks:` an optional AI check per gate, for what no command can judge.
- `limits:` cost and time caps. A `Cost $` line names each model ID with its effort.
- `approval:` globs for high-risk paths (`**/migrations/**`), added to `BUILTIN_APPROVAL` (CI, git and Claude hooks, `Makefile`...).
- `escape_hatches:` regexes for added lines that disable a check (`# noqa`).

## What the run does
1. Readiness: `testing` has a command (`security` too, if needed); set gates pass on the base, nothing uncommitted; no Test plan line diffs a bare `main`.
2. Build, per slice `T<n>` in `after:` order: a tests part on Opus makes a `test(T<n>)` commit where the done command fails, then a code part on Sonnet makes a `feat(T<n>)` commit where it passes twice, each in a new checkout; differing exit codes block as flaky.
   Each session gets `--effort` from `EFFORTS` (medium). A project `effortLevel` (`.claude/settings.local.json`, then `.claude/settings.json`) applies when a run has no `--effort`.
3. A read-only reviewer (Opus) reads the diff and flags edited tests and escape hatches; one fix round (Sonnet).
4. With `origin` and `gh`: push, and open one pull request into origin's default branch.
5. Gates, then a `REVIEW.md` session; it goes on the pull request.

## Review gates
Before `gates:`, afk.py checks the commits after the base:
- `design`: `DESIGN.md` names each changed file (a backticked path, `dir/` or glob) and each new hook event; no Test plan line diffs a bare `main`.
- `commits`: a `feat` commit changes no test or fixture. A later test edit is a `test(...)` commit where `testing` fails.
- `sessions`: a person runs each `Manual` row, adding `Run AC<n>: <who>, <time>, "<what it showed>"` to a task file but `DESIGN.md`.
- `evals`: runs `evals: command:` (env `KAIRYN_BASE`) when a changed file matches `evals: paths:`. No command: a note.

Here `scripts/evals_gate.py` wants a pass at the current hash per changed eval: run `/run-evals`, then resume.

## Where it stops
Each stop sets `status: blocked` in `STATE.md`:
- a failed check, a finding left after the fix round, or a limit;
- a slice marked `(approval)`, or a changed path matching an approval glob, unapproved;
- the merge decision.

Fix the cause on `kairyn/<task>`, then run `/kairyn:build <task>` again: it resumes at `stage:`, not at a pending merge decision. An uncommitted task folder is committed to `kairyn/<task>`. Keep the main checkout off that branch.

## Approve
- A slice: `/kairyn:build <task> approve T<n> "<words>"`.
- The merge: read the diff and `REVIEW.md`, then `/kairyn:review <task> approve "<words>"` or `reject "<reason>"`. Approve pushes, waits for the new head's checks, then merges with a merge commit; a failed check blocks. Approve again retries.

## Code in a child repo
A home repo holds the tasks; a child repo holds the code. List each child under `repos:` in `.kairyn/afk.yml`, with `path:` and its own `gates:`. Design writes `repo: <name>` in `STATE.md`.
- Task files stay on the home `kairyn/<task>` branch; code goes on `kairyn/<task>` in a child worktree.
- Sessions run there, `--add-dir` the home one. Gates and readiness use the child `gates:`.
- Each repo gets its own pull request. `REVIEW.md` goes on the child's.
- Approve merges the child, then the home. No child remote or a failed merge blocks the run; a retry skips a merged child.
- One child repo per task. No `repo:` line means the home repo.
