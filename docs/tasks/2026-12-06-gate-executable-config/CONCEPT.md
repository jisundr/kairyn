---
task: 2026-12-06-gate-executable-config
stage: grill
summary: "afk.py has a built-in list of executable-config paths; a build commit that touches one stops the run until the owner approves the slice."
---

# Concept: Flag agent edits to executable config

## Concept
afk.py has a built-in list of executable-config paths, like the default escape hatches (D1). The list covers `.claude/` settings and hooks, `.github/workflows/`, git hook folders, `Makefile` and `package.json` (D1). A build commit that touches one of these paths stops the run until the owner approves the slice with the existing approve command (D2). The afk.yml `approval:` list adds paths to the built-in list and cannot remove one (D3). Pytest script tests prove it, with no model-judged eval (D4).

## Decisions
- D1: A built-in path list in afk.py, like the default escape hatches. It covers `.claude/` settings and hooks, `.github/workflows/`, git hook folders, `Makefile` and `package.json`. (user)
- D2: A build commit that touches a listed path stops the slice until the owner approves it. The approval uses the existing approve command: reuse `backstop` and `approve_slice`. (user)
- D3: afk.yml `approval:` can add paths. It cannot remove a built-in path. (user)
- D4: Script tests only (pytest), no model-judged evals. Cost cap $5. A paid eval needs the owner's approval first. (user)

## Terms
| Term | Meaning |
|---|---|
| executable config | A file that a tool runs or reads as commands: settings, hooks, CI workflows, build scripts. |
| built-in list | The path globs in afk.py that apply in each repo, with no afk.yml line. |
| backstop | The afk.py check before the gates and review stages: each changed path that matches an approval glob needs an approval of its slice. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-12-06T23:47:30Z, "Grill answer approved by the owner, via the coordinator, 2026-12-07"
