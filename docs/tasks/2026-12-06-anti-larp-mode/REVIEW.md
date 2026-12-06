---
task: 2026-12-06-anti-larp-mode
stage: review
summary: "Each criterion has a passing test in tests/test_evidence.py; three findings fixed; each dependent eval passes at 10 runs."
---

# Review: Anti-larp mode, slice 1: the evidence check

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 The hook runs on a fixture log and message | `run_hook` in each test; `test_the_recorded_log_backs_a_fixed_claim` (recorded-shape log) |
| AC2 Claim words; negation, question, code, quote | `test_claims_finds_result_sentences_only` (15 cases), `test_claims_ignore_fenced_code` |
| AC3 No command named | `test_a_claim_with_no_command_blocks` |
| AC4 Command never ran | `test_a_command_that_never_ran_blocks_and_is_named` |
| AC5 Last run failed, with its exit code | `test_a_failed_last_run_blocks_with_its_exit_code` |
| AC6 Piped or masked | `test_a_piped_or_masked_run_backs_no_claim` (5 forms), `test_a_quoted_bar_is_no_pipe`, `test_a_background_run_backs_no_claim` |
| AC7 Fixed: fail then pass | `test_fixed_needs_a_failed_run_before_the_passing_one`, `test_fixed_in_a_code_span_is_no_fixed_claim` |
| AC8 Backed claim, no claim | `test_a_backed_claim_and_a_message_with_no_claim_give_no_block`, `test_each_command_that_ran_must_back_the_claim` |
| AC9 Milestones off, no `.kairyn/` | `test_milestones_off_still_checks_and_no_kairyn_does_not` |
| AC10 Missing or broken log | `test_a_missing_or_broken_log_never_blocks` (4 cases), `test_a_broken_event_never_fails_the_turn` |
| AC11 `rtk` both ways | `test_cd_rtk_and_whitespace_do_not_change_the_match` (6 cases) |
| AC12 20 MB under 1 s | `test_a_20_mb_log_is_checked_in_under_a_second` |
| AC13 `Stop` entry, validate | `test_hooks_json_runs_the_evidence_hook_first_at_stop`; contract gate |
| Repeat the whole message (design change) | `test_the_block_asks_for_the_whole_final_message_again`; `check` eval 10/10 |
| Block cap (design) | `test_three_blocks_in_a_row_then_a_warning_that_names_the_claims`, `test_a_stop_that_passes_resets_the_count`, `test_the_count_is_per_session` |

## Gates
accessibility, performance, observability and security: not set. evals: pass. Each eval session loads the new hook. Run 20261206T084803Z ($7.96): `init`, `upgrade`, `milestones` ($2.98), `tasks` ($4.66) 10/10; `check` 3/10 (F4). After F4: `check` 10/10 ($0.07, 20261206T085954Z); `init` and `upgrade` 10/10 at the rebased hash ($0.22, 20261206T090124Z). Total eval cost $8.26 with a $0.01 reproduction.

## Risky files
- `plugin/scripts/evidence.py`: it runs at every stop in every kairyn repo. A false claim match blocks real work, up to 3 times per stop.
- `plugin/hooks/hooks.json`: a broken entry stops every Stop hook of the plugin.

## Findings
- F1 (fixed, 0006e3c and d78634b): "fixed" in a code span such as `--fixed-strings` made the claim need a failed run.
- F2 (fixed, d78634b): the `read_log` docstring named two values; it returns three.
- F4 (fixed, 8048d4d and 897339f; owner's option A): a block made the worker's last message a one-line reply, so `/kairyn:check` lost its report (`check` eval 3/10). The reason now asks for the whole final message again.
- F3 (open, accepted as K1 and K2): workers often pipe test output (`| tail`). Each such claim blocks until the worker runs the plain command. The real-log check on this build session showed it.

Decision: pending
