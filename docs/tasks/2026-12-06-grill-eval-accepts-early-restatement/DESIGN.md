---
task: 2026-12-06-grill-eval-accepts-early-restatement
stage: design
summary: "Option A: a pure restatement check, a reactive scripted reply and a clean PATH in the grill eval; evals/ and tests/ only."
---

# Design: The multi-turn grill eval must accept an early restatement

## Approach
Option A. It keeps the 5 scripted turns, so the turn indexes stay fixed (stop at turn 3). Pure functions in `evals/checks.py` and `evals/runner.py` hold each rule, so pytest proves each one with no `claude` call. No file in `plugin/` changes (D2). The idea commit sets the idea to committed in `docs/backlog/`.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | Keep 5 turns. A callable prompt sends the neutral reply after a restatement. New pure checks: `restatement_problems`, an approval window in the gate. A clean PATH helper for the grill session. | About 120 lines in 5 files. | A grill that takes the neutral reply as approval fails R5 (K1). |
| B | Variable length script: after a restatement, skip to the stop. Checks find the stop turn from the sent replies. | `claude_session` change, every grill check reindexed. | More changes to checks that pass now. |

## Tasks
- T1: Restatement check (tracer bullet). `checks.restatement_problems(turns, stop=3)`: the first turn at or before the stop with `grill: done`; CONCEPT.md at that turn has a filled `## Concept` and at least one `D<n>` per question in the answered turns (`range(min(k, 2))`). `asserts.restates_answers` calls it; `grill.yaml` adds metric `restates_answers: 0.9`. Files: `evals/checks.py`, `evals/promptfoo/asserts.py`, `evals/promptfoo/grill.yaml`, `tests/test_grill_checks.py`. Done: `uv run pytest tests/test_grill_checks.py` exits 0.
- T2: Neutral reply and approval window. `runner.grill_reply(turns)` returns the neutral reply when a snapshot has `grill: done`, else the accept. `run_grill` uses it for turns 1 and 2 and records each sent reply as `user` in the turn. `grill_approval_gate` checks `Approval: Jayson De los Reyes, 2026-12-06T08:36:42Z, "The owner approved the design (option A)."` from the restatement turn to the stop. The judge prompt quotes the `user` replies. Files: `evals/runner.py`, `evals/promptfoo/asserts.py`, `tests/test_grill_checks.py`. after: T1. Done: `uv run pytest tests/test_grill_checks.py` exits 0.
- T3: Clean PATH. `runner.clean_env(work)` makes `<work>/bin` with one symlink to `claude` and sets PATH to it plus `/usr/bin:/bin:/usr/sbin:/sbin`. `run_grill` passes it to `claude_session`. Files: `evals/runner.py`, `evals/promptfoo/provider.py`, `tests/test_grill_checks.py`. after: T1. Done: `uv run pytest tests/test_grill_checks.py` exits 0.
- T4: Docs and eval run. Note the restatement rule in `.harness/workflows/testing-and-evals.md` if the budget allows; run `harness_docs.py --write`. Run `grill.yaml` at 10 runs. Files: `.harness/workflows/testing-and-evals.md`. after: T2, T3. Done: `uv run pytest` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 pass at turn 1, 2, stop | T1 | `test_restatement_passes_at_turn_1_2_and_stop` |
| AC2 fail with no restatement | T1 | `test_restatement_missing_by_stop_fails` |
| AC3 fail with too few decisions | T1 | `test_restatement_needs_a_decision_per_answer` |
| AC4 fail on "Not confirmed yet." | T1 | `test_restatement_needs_a_concept` |
| AC5 neutral reply after restatement | T2 | `test_grill_reply_is_neutral_after_restatement` |
| AC6 gate fails on early approval | T2 | `test_approval_gate_fails_on_approval_after_early_restatement` |
| AC7 old turn cuts still pass | T1 | existing `test_finished_turn_*`, `test_round_decisions_skip_the_restated_turn` |
| AC8 PATH has no owner tools | T3 | `test_clean_env_path_has_only_claude` |
| AC9 judge quotes sent replies | T2 | `test_grill_judge_prompt_quotes_sent_replies` |
| AC10 pytest and eval pass under $10 | T4 | `uv run pytest`; `/run-evals grill` at 10 runs, read `summary.md` |

Approval: Jayson De los Reyes, 2026-12-06T08:36:42Z, "The owner approved the design (option A)."
