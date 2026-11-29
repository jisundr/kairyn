# kairyn

An agentic SDLC that grows with your repo.

**kairyn** is a Tagalized spelling of *cairn*: stacked stones that mark a trail. Each stage is a marker; every run adds a stone.

## Install (Claude Code)

```
/plugin marketplace add jisundr/kairyn
/plugin install kairyn@kairyn
```

## What you get in your repo

`/kairyn:init` sets up `.kairyn/` (stages, templates, learnings, a manifest), `docs/tasks/`, and a `.harness/` of short workflow docs with size budgets. It adds a block to your `CLAUDE.md` (created if needed) that points Claude to those docs. Nothing you already have is overwritten.

`/kairyn:check` verifies doc headers and size budgets (`write` refreshes the indexes). `/kairyn:backlog` writes `.kairyn/backlog.html`, an idea page. `/kairyn:tasks` shows the open task in Claude Code's task list.

`/kairyn:upgrade` brings those files up to a newer plugin and keeps your edits. A session-start hook says when to run it.

After design approval, `/kairyn:build` builds, gates and reviews with no user turns, then stops: you approve the merge with `/kairyn:review`.

No repo yet? `/kairyn:product <idea>` grills an idea into a researched one-page concept; `/kairyn:product-setup` makes it backlog ideas.

## Layout

```
.
├── .claude-plugin/marketplace.json   # marketplace entry pointing to ./plugin
├── plugin/                           # the kairyn plugin
│   ├── .claude-plugin/plugin.json
│   ├── commands/                     # /kairyn:init, check, backlog, tasks, upgrade, release
│   ├── skills/                       # one per stage: /kairyn:<stage>, e.g. /kairyn:design, /kairyn:idea, /kairyn:triage
│   ├── agents/                       # for /kairyn:product
│   ├── hooks/hooks.json              # SessionStart: warn when kairyn files are older
│   ├── scripts/                      # afk.py, init, verify, upgrade, checkers
│   ├── harness/                      # .harness/ and CLAUDE.md block for your repo
│   ├── stages/                       # copied into .kairyn/stages/: REQUIREMENTS, DESIGN, BACKLOG, ...
│   ├── templates/                    # STATE.md, one per stage output
│   └── release-hashes.json           # file hashes per release
├── tests/                            # fast tests (pytest)
├── evals/                            # evals that run real claude sessions
├── .harness/                         # dev workflows for kairyn
├── CLAUDE.md                         # loaded every session; points to .harness
└── README.md
```

## How tasks are stored

Each task gets a folder in your repo, with a `STATE.md` and one file per stage:

```
docs/tasks/<YYYY-MM-DD>-<slug>/
├── STATE.md              # front matter = current state, body = log
└── REQUIREMENTS.md       # ends with an approval line
```

When the change merges, `/kairyn:close` leaves an ADR (for a load-bearing decision) and a `CHANGELOG.md` line, then deletes the folder. When `.kairyn/learnings.md` passes half its budget, close runs retro to move or drop learnings.

## Tests and evals

**Tests** are fast and free:

```bash
uv run pytest
```

**Evals** run real `claude` sessions N times and check a pass rate, so they cost tokens. Each runs only when its plugin files changed:

```bash
uv run python evals/run.py              # only evals whose dependencies changed
uv run python evals/run.py --all-evals  # everything
```

Evidence: `evals/results/<run-id>/`. Details: [testing and evals](.harness/workflows/testing-and-evals.md).

## Contributing

Development workflows (tests, evals, changing a stage, PRs) are documented in [.harness/](.harness/README.md).

## License

MIT
