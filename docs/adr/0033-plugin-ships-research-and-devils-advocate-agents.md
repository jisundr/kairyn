# 33. The plugin ships its first agents: research and a devil's advocate

Date: 2026-11-29

## Status
Accepted

## Context
Task 2026-11-29-product-grill. The owner asked for research, a devil's advocate and unbiased recommendations (D11). Until now no kairyn stage used a subagent, and the code grill chose none (ADR 0027). Critical judgment runs on Opus (ADR 0019).

## Decision
- `plugin/agents/product-research.md` runs on Sonnet with WebSearch, WebFetch, Bash (only `agent-reach` search and read, and `command -v`) and the Chrome tools by name. A plugin agent can name the session's MCP tools in `tools:`, but cannot add an MCP server (D12).
- `plugin/agents/devils-advocate.md` runs on Opus with a fresh context (`omitClaudeMd`). It reads only the concept file and returns the case against plus the evidence gaps: unsourced world claims, unmarked proposals, made-up "research found" and unmarked "nothing found" claims (D13).
- A subagent cannot ask the user, so the grill asks: installs, logins, gaps only the user knows.
- `plugin/agents/*.md` gets a 500-token budget, as `.claude/agents/*.md` has.

## Consequences
- Each product grill costs more: one Sonnet research run and one Opus pass.
- The `product` skill does not pre-approve `Bash(agent-reach:*)`, which would cover login and uninstall too.
