---
task: 2026-11-30-ban-git-diff-main-in-test-plans
stage: grill
summary: "A design-gate lint fails a Test plan command that diffs against a bare local main; it names origin/main or the merge base."
---

# Concept: Ban git diff main in Test plan commands

## Concept
A stale local `main` makes a Test plan check fail or pass for reasons outside the change. A lint rule in the design gate reads the `## Test plan` section of `DESIGN.md`. It fails on a command that diffs against a bare `main`: `git diff main`, `main...HEAD` or `main..`. The failure message tells the author to use `origin/main` or the merge base. The rule runs when the design is approved.

## Decisions
- D1: The fix is a lint rule in the design gate, not a stage instruction. (user)
- D2: The rule fails Test plan commands with a bare main diff: `git diff main`, `main...HEAD`, `main..`. (user)
- D3: The failure message says to use `origin/main` or the merge base. (user)
- D4: The rule is checked when the design is approved. (user)

## Terms
| Term | Meaning |
|---|---|
| bare main | `main` with no remote prefix, such as `origin/`, so the local branch |
| Test plan command | a command in the `## Test plan` section of `DESIGN.md` |

## Open branches
- None

Approval: Jayson De los Reyes (via the coordinator), 2026-11-30T13:13:40Z, "A design-gate lint rule fails Test plan commands with a bare main diff (git diff main, main...HEAD, main..). The message says to use origin/main or the merge base. Checked when the design is approved."
