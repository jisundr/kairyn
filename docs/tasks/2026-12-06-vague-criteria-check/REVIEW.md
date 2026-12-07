---
task: 2026-12-06-vague-criteria-check
stage: review
summary: "Each criterion has a passing test; requirements eval 10/10 at $25.50; two accepted limits of the word rules."
---

# Review: A script flags vague words in acceptance criteria

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 each D1 word fails, exit 1 | `test_each_listed_word_fails_once` (10 cases) |
| AC2 limit and unit pass, exit 0 | `test_number_limit_or_unit_passes` (5 cases) |
| AC3 FAIL line content | `test_fail_line_names_file_criterion_text_and_word`, `test_problems_api` |
| AC4 code spans and references | `test_code_span_and_reference_are_not_read` |
| AC5 obvious forms | `test_each_form_fails_once` (12 cases), `test_more_efficient_fails_on_its_listed_word` |
| AC6 criteria section only | `test_only_acceptance_criteria_are_read`, `test_whole_words_only` |
| AC7 readiness blocks | `test_readiness_blocks_a_vague_criterion`, `test_readiness_passes_a_measurable_criterion` |
| AC8 hook blocks a pending file | `test_hook_blocks_a_pending_vague_criterion`, `test_hook_is_silent_when_clean_or_approved`, `test_hooks_json_runs_criteria_hook_at_stop` |
| AC9 no second block | `test_hook_does_not_block_twice`, `test_hook_never_fails_the_turn` |
| AC10 pytest, standard library | `uv run pytest` 1207 passed; `test_criteria_imports_standard_library_only`; `test_python39.py` imports each script on 3.9 |

## Gates
- evals: only `requirements` ran: 10/10 runs on each metric, `specified` 9/10 (need 9), quality mean 4.5, cost $25.50 (run 20261207T002526Z). No session got a vague-word block. `upgrade` (coordinator's call, for `release-hashes.json`): upgrade_ran 10/10, reports_conflict 9/10 (need 9), $0.07 (run 20261207T005203Z). The other evals are not run by the owner's choice.
- accessibility, performance, observability, security: not set.

## Risky files
- `plugin/hooks/hooks.json`: every session in a consumer repo runs the new Stop hook.
- `plugin/scripts/afk.py`: readiness now blocks an old task with a vague criterion (K2).

## Findings
- F1: A limit or unit word that is not a measure passes a criterion: `easy to use over time` or `simple lines`. Accepted: the owner set the A2 lists; a digit is the common case.
- F2: A pending REQUIREMENTS.md with a vague criterion blocks one stop of each turn in every session of the repo until it is fixed. Accepted: that is R7; `stop_hook_active` stops a loop (K1).

Decision: pending
