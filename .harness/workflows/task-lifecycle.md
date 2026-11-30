---
title: Task lifecycle
summary: "Task folders, STATE.md fields and log format, and the clock rule for timestamps."
read_when: "changing STATE.md, task folders or timestamps"
load: on-demand
---

# Task lifecycle

Each unit of work is a task with its own folder in the user's repo:

```
docs/tasks/<YYYY-MM-DD>-<slug>/
├── STATE.md            front matter = current state, body = log
├── REQUIREMENTS.md     output of the requirements stage (one file per stage, upper case)
└── DESIGN.md           output of the design stage
```

Stage outputs are files, not chat, so later stages (in a fresh context) and people in git can read them.

Each output starts with front matter: `task` (folder name), `stage` and a one-line `summary`. Identity only: task state stays in `STATE.md`. `checks.output_header_problems` enforces it in the requirements eval.

## STATE.md

Front matter is the source of truth. Read it, not the log, to find where a task is.

| Key | Meaning |
|---|---|
| `task`, `title` | Folder name and a human title |
| `stage` | Current stage |
| `status` | `in-progress`, `blocked` or `done` |
| `stages` | Each stage: `pending`, `in-progress` or `done` |
| `created`, `updated` | UTC timestamps |

The body is a `# Log`, newest entry last, one bullet per event (older logs: plain lines):

```
- <timestamp> [<stage>] <summary of what happened>
```

When a stage finishes it sets its own stage to `done`, updates `updated`, then:
- another stage follows: set `stage` to it and keep `status: in-progress`
- it was the last stage: leave `stage` and set `status: done`
- waiting on the user: set `status: blocked` and log why

Open questions are not tracked in `STATE.md`. They live in `REQUIREMENTS.md`, and waiting on the user is expressed with `status: blocked`.

`requirements` always ends blocked: `REQUIREMENTS.md` ends with `Approval: pending` until the user approves in chat. The agent then writes `Approval: <git user.name>, <timestamp>, "<the user's words>"` and moves the task to `design`. `design` ends the same way with `DESIGN.md`; its approval moves the task to `build`. `afk.py` then runs `build`, `gates` and `review`, and `/kairyn:review approve` writes `Decision:` in `REVIEW.md` and sets `status: done`. `checks.approval_problems` enforces the approval forms.

## Time

The model cannot see the clock, and invented timestamps showed up as `T00:00:00Z`. Stages must get them from the system:

```bash
date +%Y-%m-%d                    # folder date
date -u +%Y-%m-%dT%H:%M:%SZ       # created, updated, log lines
```

The requirements eval rejects timestamps that are unparseable, look like placeholders (`T00:00:00Z`, `T12:00:00Z`) or fall outside the run's time window.

## Where the template lives

`plugin/templates/STATE.md` is copied to `.kairyn/templates/STATE.md` by init, and the requirements stage creates each task's `STATE.md` from it. Changing the format means updating the template, `_template.md`'s State update section, the stage files, `tests/test_static.py` and the eval checks in `evals/checks.py`.

## Close a task

After a task's change merges, `/kairyn:close <task>` runs `CLOSE.md`. A task merged by hand, not by `/kairyn:review approve`, needs `close.py record-merge` first: it reads the merged pull request through `gh` (`--pr <n>`, else the last `PR #<n>` in `STATE.md`, else its branch) and writes `status: done` and a `Decision:` line. Close writes an ADR in `docs/adr/` per load-bearing decision, a `## Unreleased` line in `CHANGELOG.md` and learnings. Then `close.py` deletes the task folder and its closed backlog files, but keeps an uncommitted idea of the task (`UNCOMMITTED:`); the `Stop` hook commits it at requirements approval. With no git, it first copies them to `.kairyn/archive/`. If `learnings.md` is past half its budget, it prints `RETRO:` and the stage runs `RETRO.md`. `/kairyn:release <version>` moves `## Unreleased` to the version and tags it locally; you push. Here, run `plugin/scripts/close.py`, not the installed one.
