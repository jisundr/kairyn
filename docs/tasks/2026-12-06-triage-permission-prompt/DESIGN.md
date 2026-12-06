---
task: 2026-12-06-triage-permission-prompt
stage: design
summary: "digest prints a /kairyn:triage line built from decide's choices; a new backlog.py apply runs that line in the skill's own turn."
---

# Design: Triage applies the owner's decisions with no permission prompt

## Approach
Option B. `digest` ends with the decisions line (R1-R3). A new `backlog.py apply '<line>'` parses the line and calls `decide` once for each entry (R5, R6). The skill runs one `python3` command in its own turn, under its `allowed-tools` (D1, D2). The line slots come from the same table that `decide` uses (`DECISIONS` and a slot map), not from a fixed text, so a change to what `decide` accepts changes the line too. The parse is in a script, so a pytest shows it, with no eval (D3, D4).

Line form (A1). Entries are separated by `; `. Each entry is `<idea path> <decision> [<values>] because <reason>`:
`/kairyn:triage docs/backlog/<file>.md keep <effort> <impact> | park <YYYY-MM-DD> | drop because <reason>; docs/backlog/<file2>.md ...`
A stale park also shows `renew <YYYY-MM-DD>`. A filled entry: `docs/backlog/x.md keep low high because the owner hits it`. `apply` reads `keep <effort> <impact>`, `park|renew <date>` and `drop`; a bad entry prints its `FAIL:` line and the other entries apply (A3).

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | `digest` prints the line. The skill reads a typed line and runs `decide` once per entry. | About 15 lines of Python, skill and stage text. | The model parses the line: an eval, not a pytest, shows R5 and R6. K1 stays. |
| B (chosen) | A, plus `backlog.py apply '<line>'`: it parses the line and calls `decide` per entry. The skill runs it. | About 50 lines of Python and tests. | A reason that contains `; ` or ` because ` splits wrong; `apply` splits on the first ` because ` and the owner edits the line. K1 stays. |
| C | Add `Bash(python3:*)` to the repo settings allow list. | 1 line. | Breaks D2. |

## Tasks
- T1: Tracer bullet. `digest` ends with the decisions line; slots come from `DECISIONS` and a new slot map; `renew` only for a stale park. Files: `plugin/scripts/backlog.py`, `tests/test_backlog.py`. Done: `uv run pytest tests/test_backlog.py` exits 0.
- T2: `backlog.py apply '<line>'`: parse each entry, call `decide`, print each result or `FAIL:` line, exit 1 if any entry fails. Files: `plugin/scripts/backlog.py`, `tests/test_backlog.py`. after: T1. Done: `uv run pytest tests/test_backlog.py` exits 0.
- T3: Instructions. The skill: with a decisions line in `$ARGUMENTS`, run `apply` and show its output; else end the proposals with the digest's line, filled. `plugin/stages/BACKLOG.md` triage steps say the same. Bump the plugin version, `CHANGELOG.md` `## Unreleased`, `scripts/release_hashes.py --write`, `plugin/scripts/upgrade.py --root .` (updates `.kairyn/stages/BACKLOG.md`). Files: `plugin/skills/triage/SKILL.md`, `plugin/stages/BACKLOG.md`, `.kairyn/stages/BACKLOG.md`, `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `CHANGELOG.md`, `tests/test_backlog.py`. after: T2. Done: `uv run pytest` and `claude plugin validate plugin` exit 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 digest ends with one `/kairyn:triage ` line that names each listed file | T1 | pytest: inbox idea and stale park; last line starts with `/kairyn:triage ` and names both paths. |
| AC2 the line has the keep, park, renew and drop slots and a reason slot | T1 | pytest: the inbox entry has keep, park and drop; the stale park entry adds renew; each has `because <reason>`. |
| AC3 nothing to triage prints no line | T1 | pytest: empty backlog prints only `Nothing to triage.` |
| AC4 skill and both BACKLOG.md copies say to end with the filled line and to apply a typed line | T3 | pytest: text checks for `backlog.py apply` and the line in all three files. Plus T2 pytest: `apply` with two entries changes those two ideas only; one bad entry prints `FAIL:` and the other applies. |
| AC5 no settings file or `allowed-tools` line changes | T3 | Manual: `git diff origin/main --stat` and the SKILL.md diff in review. |
| AC6 the typed line applies with no permission prompt | T3 | Manual: in a real session, run `/kairyn:triage`, type the line it prints; no permission prompt. A manual PR test-plan row. |
| AC7 one bad entry prints `FAIL:`, the others apply | T2, T3 | Manual, same session: one entry with no date for park. |

Approval: Jayson De los Reyes, 2026-12-06T08:35:11Z, "Approved the design (option B); cap raised to $12 for the 10-run triage eval (owner, via the coordinator, 2026-12-06)"
