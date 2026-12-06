---
task: 2026-12-06-grill-eval-accepts-early-restatement
stage: review
summary: "AC1-AC9 have passing tests. AC10: grill passes every metric, but grill_from_idea in grill.yaml failed 8/10 (need 9). Run at $6.86."
---

# Review: The multi-turn grill eval must accept an early restatement

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 pass at turn 1, turn 2 and the stop turn (R1) | `test_restatement_passes_at_turn_1_2_and_stop`; BUILD.md T1 (eac4ba5 red 1, 5fca97e green 0) |
| AC2 fail with no restatement by the stop (R1) | `test_restatement_missing_by_stop_fails` (no restatement, and a restatement at turn 4) |
| AC3 fail with too few decisions (R2) | `test_restatement_needs_a_decision_per_answer` |
| AC4 fail on "Not confirmed yet." (R3) | `test_restatement_needs_a_concept` (also an empty section) |
| AC5 neutral reply after a restatement (R4) | `test_grill_reply_is_neutral_after_restatement`, `test_run_grill_sends_and_records_the_neutral_reply`; BUILD.md T2 |
| AC6 gate fails on an early approval (R5) | `test_approval_gate_fails_on_approval_after_early_restatement` |
| AC7 old turn cuts still pass (R6) | existing `test_finished_turn_*`, `test_round_decisions_skip_the_restated_turn`; `testing` gate pass |
| AC8 PATH has no owner tools (R7) | `test_clean_env_path_has_only_claude`, `test_run_grill_starts_claude_with_the_clean_path`; BUILD.md T3 |
| AC9 judge quotes the sent replies (R8) | `test_grill_judge_prompt_quotes_sent_replies` |
| AC10 pytest passes; grill.yaml at 10 runs passes every gate under $10 | `testing` gate pass. Run 20261206T093747Z `summary.md`: grill passes all 9 metrics (`restates_answers 10/10`, `grill_approval_gate 10/10`) and quality (mean 4.5, min 4); total $6.86. `grill_from_idea 8/10 (need 9)` is FAIL: finding F1 |
| NFR observability: `summary.md` shows `restates_answers` | Run 20261206T093747Z: `restates_answers 10/10 (need 9, 90%)` |

## Gates
- accessibility: not set (REQUIREMENTS.md: not applicable).
- performance: not set (REQUIREMENTS.md: not applicable).
- observability: not set. The need has evidence in `summary.md` (see Criteria).
- security: not set (REQUIREMENTS.md: not applicable; the clean PATH is R7).
- evals: pass with "no path matched". The gate did not run the grill eval for this `evals/` change. The manual run 20261206T093747Z is the only eval evidence.
- BUILD.md flag: `tests/test_grill_checks.py` was edited in the fix round. The `commits` gate passed after a later resume.
- BUILD.md reviewer findings: none.

## Risky files
- `evals/runner.py`: `run_grill` and `grill_reply` choose each scripted reply for every grill eval run. A wrong reply changes every grill result, and `clean_env` controls which tools the session can find.
- `evals/promptfoo/asserts.py`: `grill_approval_gate` now checks a window of turns. A false pass hides a grill stage that takes a neutral reply as approval (K1).
- `evals/checks.py`: `restatement_problems` is the new pass rule. A count error passes a restatement that loses answers.

## Findings
- F1: AC10 says `grill.yaml` "passes every gate". The run has one FAIL: `grill_from_idea 8/10 (need 9)` ("8 question marks", "reply takes nothing from the idea"). This change does not touch that scenario: `run_from_idea` does not call `clean_env` or `grill_reply`. The human must accept this, or ask for a new run.
- F2: The eval ran at e99fd36. That commit is not an ancestor of HEAD, and its `summary.md` is in another checkout (`~/orca/workspaces/kairyn/clownfish/evals/results/20261206T093747Z/`). `git diff e99fd36 HEAD` shows no change in `evals/runner.py`, `evals/promptfoo/asserts.py` or `evals/promptfoo/grill.yaml`; the `evals/checks.py` change is in backlog checks only. So the grill code that ran is the same, but the evidence is not in this branch.
- F3: `test_grill_yaml_notes_the_restatement_rule` only checks that a comment in `grill.yaml` names `restates_answers` and `GRILL_NEUTRAL`. It checks no behaviour; `test_restates_answers_assert_and_metric` already checks the metric.
- F4: Changes outside DESIGN.md, both small: T4 named `.harness/workflows/testing-and-evals.md`, but the diff does not change it (the note is a comment in `grill.yaml`; the design said "if the budget allows"). T3 named `evals/promptfoo/provider.py`, but it does not change (`run_grill` calls `clean_env` itself).
- F5: Three places find "grill done" in three ways: `restatement_problems` (`state_fields` and `GRILL_STAGE`), `grill_approval_gate` (`state_fields` and the literal `"grill"`) and `runner.grill_reply` (a regex). If they disagree on a turn, the reply and the checks use different restatement turns.
- F6: `clean_env` calls `symlink_to(shutil.which("claude"))`. With no `claude` on PATH, this gives a `TypeError`, not a clear message.

Decision: pending
