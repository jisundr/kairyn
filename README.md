# kairyn

An agentic SDLC that grows with your repo.

**kairyn** is a Tagalized spelling of *cairn*: stacked stones that mark a trail. Each stage is a marker; every run adds a stone.

## Requirements

- Claude Code, git, and `python3` 3.9+ (standard library only)
- An authenticated `gh` CLI for `/kairyn:build`, `/kairyn:review` and `/kairyn:close`
- Optional: [agent-reach](https://github.com/Panniantong/Agent-Reach) for the product-research agent, `tmux` for milestones

## Quickstart

1. Install: `/plugin marketplace add jisundr/kairyn`, then `/plugin install kairyn@kairyn`
2. In your repo: `/kairyn:init`
3. Start a task: `/kairyn:requirements <what you want>`

## Safety

`/kairyn:build` runs `claude --permission-mode bypassPermissions` unattended, in a git worktree on a `kairyn/<task>` branch. The session can run any command without asking. Review its pull request before you merge.

## What you get in your repo

`/kairyn:init` sets up `.kairyn/` (stages, templates, learnings, a manifest), `docs/tasks/`, and a `.harness/` of short workflow docs with size budgets. It adds a block to your `CLAUDE.md` (created if needed) that points Claude to those docs, and lists its generated local files in `.gitignore`. Nothing you already have is overwritten.

`/kairyn:check` verifies doc headers and size budgets (`write` refreshes the indexes). `/kairyn:backlog` writes `.kairyn/backlog.html`, an idea page. `/kairyn:tasks` shows the open task in Claude Code's task list.

`/kairyn:upgrade` brings those files up to a newer plugin and keeps your edits. A session-start hook says when to run it.

After design approval, `/kairyn:build` builds, gates and reviews with no user turns, then stops: you approve the merge with `/kairyn:review`.

No repo yet? `/kairyn:product <idea>` grills an idea into a researched one-page concept; `/kairyn:product-setup` makes it backlog ideas.

## Layout

`plugin/` is the plugin: `commands/`, `skills/` (one per stage: /kairyn:design, /kairyn:idea, /kairyn:triage, ...), `agents/`, `hooks/`, `scripts/` (afk.py, init, upgrade, checkers), and the `harness/`, `stages/` (REQUIREMENTS, DESIGN, BACKLOG, ...) and `templates/` that init copies. `tests/` and `evals/` verify it; `.harness/` holds kairyn's own dev workflows.

## How tasks are stored

Each task gets a folder in your repo, with a `STATE.md` and one file per stage:

```
docs/tasks/<YYYY-MM-DD>-<slug>/
├── STATE.md              # front matter = current state, body = log
└── REQUIREMENTS.md       # ends with an approval line
```

When the change merges, `/kairyn:close` leaves an ADR (for a load-bearing decision) and a `CHANGELOG.md` line, then deletes the folder. When `.kairyn/learnings.md` passes half its budget, close runs retro to move or drop learnings.

## Tests and evals

`uv run pytest` runs the fast tests. Evals run real `claude` sessions, so they cost tokens: `uv run python evals/run.py` runs those whose plugin files changed. Details: [testing and evals](.harness/workflows/testing-and-evals.md).

## Contributing

Development workflows (tests, evals, changing a stage, PRs) are documented in [.harness/](.harness/README.md).

## License

MIT
