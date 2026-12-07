---
task: 2026-12-06-vague-criteria-check
stage: design
summary: "Option A: a new criteria.py with a check command and a Stop hook, called by afk.py readiness; pytest only, then a 10-run requirements eval."
---

# Design: A script flags vague words in acceptance criteria

## Approach
Option A. One new standard-library script, `plugin/scripts/criteria.py`, holds every rule, so pytest proves each one with no `claude` call. `afk.py` readiness imports it (R6). A new `Stop` entry in `plugin/hooks/hooks.json` runs `criteria.py hook` (R7). No stage text changes (D5). No shipped harness doc changes: a change under `plugin/harness/` makes the evals gate ask for 10 more evals. The rules go in the docstrings of `criteria.py` and `afk.py`.

Rules in `criteria.py`:
- Criteria: each `- ` item under `## Acceptance criteria`, up to the next `## ` or `Approval:` line. A `[ ]` or `[x]` box is cut. Criteria are numbered from 1.
- Before the match, cut code spans and references in parentheses such as `(R1)`, `(R1, R2)`, `(A2)`, `(D1)`, `(K1)`.
- Vague forms (A1), whole word, any case: `fast|faster|fastest`, `quick|quicker|quickest|quickly`, `easy|easier|easiest|easily`, `simple|simpler|simplest|simply`, `intuitive|intuitively`, `user-friendly|user friendly`, `seamless|seamlessly`, `robust|robustly`, `efficient|efficiently`, `flexible|flexibly`.
- A criterion passes when it has a digit, a number word one to ten, a limit or a unit from A2.
- FAIL line: `FAIL: <path>: criterion <n>: "<criterion text>": vague word "<form>" with no number, limit or unit`. One line for each distinct form.
- `check <file>...`: prints the FAIL lines, exits 1 if any, else prints nothing and exits 0.
- `hook --root <repo>`: reads the hook JSON on stdin. If `stop_hook_active` is set, it prints nothing (K1). Else it checks each `docs/tasks/*/REQUIREMENTS.md` with an `Approval: Jayson De los Reyes, 2026-12-07T00:16:26Z, "The owner (Jayson De los Reyes, 2026-12-07) approved the design (option A, with the Stop hook) and a cap of $32 for this idea."` line. If there are FAIL lines, it prints `{"decision": "block", "reason": ...}`. An error exits 0, so the hook never fails the turn.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | New `criteria.py` (check, hook). `afk.py` readiness calls it. One new Stop entry in `hooks.json`. | About 120 lines of code and 150 lines of tests in 6 files. Evals the gate asks for: about $35, see Eval run. | Each eval session loads the new hook. A requirements eval session can get a block and fix a criterion: the eval run shows it. |
| B | As A, but `backlog.py hook` runs the check, so `hooks.json` does not change. | The same code. Evals: `milestones` and `tasks` drop, but `backlog.py` adds `close`, `idea`, `triage`, `grill`, `product`. | Mixes two jobs in one script. More evals, not fewer. |
| C | As A, and the readiness and Stop hook rules go in the shipped `afk-run.md`. | Adds `design`, `idea`, `triage`, `retro` and the full set to the evals gate. | Cost far over the $5 cap for one line of doc. |

## Tasks
- T1: The check (tracer bullet). `criteria.py`: `criteria(text)`, `problems(text, path)` and the `check` command. Files: `plugin/scripts/criteria.py` (new), `tests/test_criteria.py` (new). after: none. Done: `uv run pytest tests/test_criteria.py` exits 0.
- T2: Readiness. In `afk.py` `readiness()`, before the bare-main check, call `criteria.problems` on the task's REQUIREMENTS.md. Any problem raises `Blocked("readiness: " + "; ".join(problems))`. Add one line to the module docstring. Files: `plugin/scripts/afk.py`, `tests/test_afk_vague_criteria.py` (new). after: T1. Done: `uv run pytest tests/test_afk_vague_criteria.py tests/test_afk.py` exits 0.
- T3: Stop hook. The `hook` command, and one entry in the `Stop` list of `plugin/hooks/hooks.json` with `timeout: 5`. Files: `plugin/scripts/criteria.py`, `plugin/hooks/hooks.json`, `tests/test_criteria.py`. after: T1. Done: `uv run pytest tests/test_criteria.py` exits 0.
- T4: Release files. Bump `version` in `plugin/.claude-plugin/plugin.json`. Run `uv run python scripts/release_hashes.py --write` and `python3 plugin/scripts/upgrade.py --root .`. Add `plugin/scripts/criteria.py` and `plugin/hooks/hooks.json` to `# depends:` in `evals/promptfoo/requirements.yaml`. Files: `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `evals/promptfoo/requirements.yaml`. after: T2, T3. Done: `uv run pytest` exits 0 and `claude plugin validate plugin` exits 0.
- T5: Eval run, after the owner says yes to the cost. Run the evals in Eval run at 10 runs with `/run-evals`. Quote each pass rate and cost from `summary.md`. Files: none. after: T4. Done: `python3 scripts/evals_gate.py` exits 0.

## Eval run
The `evals` gate (`scripts/evals_gate.py`) asks for each eval whose `# depends:` matches a changed file. Costs are the last 10-run costs from `summary.md`. `(guess)` marks a cost with no record.

| Eval | Why | Last 10-run cost |
|---|---|---|
| requirements (4 scenarios) | coordinator; T4 adds the hook to its depends | $15.25 for 3 scenarios (run 20261123T032454Z) + about $4.50 (guess) = about $20 |
| build, gates, review | `afk.py` changes | about $9 (afk-pr-base task record) |
| milestones, tasks | `hooks.json` changes | $2.98 + $4.66 (run 20261206T084803Z) |
| check, init | a new file in `plugin/scripts/` | about $0.30 with `upgrade` (run 20261206T084803Z) |
| Total | | about $37 (guess) |

The total is over the $5 cap (D6). The owner chooses the set. The smallest set that answers the coordinator is `requirements` alone, about $20. Without a pass for the others, the `evals` gate fails and REVIEW.md names them.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 each D1 word fails, exit 1 | T1 | `test_each_listed_word_fails_once` (parametrized, 10 words) |
| AC2 limit and unit pass, exit 0 | T1 | `test_number_limit_or_unit_passes` |
| AC3 FAIL line names file, criterion, text, word | T1 | `test_fail_line_names_file_criterion_text_and_word` |
| AC4 code spans and references are not read | T1 | `test_code_span_and_reference_are_not_read` |
| AC5 obvious forms fail and are named | T1 | `test_each_form_fails_once` (parametrized, 12 forms) |
| AC6 only the criteria section | T1 | `test_only_acceptance_criteria_are_read` |
| AC7 readiness blocks, no `claude` call | T2 | `test_readiness_blocks_a_vague_criterion` |
| AC8 hook blocks a pending file, else silent | T3 | `test_hook_blocks_a_pending_vague_criterion`, `test_hook_is_silent_when_clean_or_approved` |
| AC9 no block when `stop_hook_active` | T3 | `test_hook_does_not_block_twice` |
| AC10 pytest exits 0, standard library only | T1, T4 | `uv run pytest`; `test_criteria_imports_standard_library_only` |

Approval: Jayson De los Reyes, 2026-12-07T00:16:26Z, "The owner (Jayson De los Reyes, 2026-12-07) approved the design (option A, with the Stop hook) and a cap of $32 for this idea."
